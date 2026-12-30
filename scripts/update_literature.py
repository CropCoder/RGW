#!/usr/bin/env python3
"""RGW PubMed metadata intake; stdlib only. No automatic gene-curation claims.
NCBI policies: https://www.ncbi.nlm.nih.gov/home/about/policies/
NCBI E-utilities: https://www.ncbi.nlm.nih.gov/books/NBK25497/
"""
import argparse
import datetime as dt
import html
import json
import os
from pathlib import Path
import re
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
QUERY = ('(wheat[tiab] OR Triticum[tiab] OR Aegilops[tiab]) AND '
         '(resistan*[tiab] OR susceptib*[tiab] OR immunity[tiab]) AND '
         '(rust[tiab] OR mildew[tiab] OR fusarium[tiab] OR '
         'septoria[tiab] OR zymoseptoria[tiab] OR blotch[tiab] OR '
         'blast[tiab] OR bunt[tiab] OR smut[tiab] OR '
         'mosaic[tiab] OR disease[tiab] OR pathogen*[tiab])')
FIELDS = ("pmid", "title", "authors", "journal", "published", "url",
          "topic", "summary_en", "summary_zh", "review_status")
MONTHS = {m.lower():i for i, m in enumerate(
    ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]) if m}

def clean(s):
    return " ".join(html.unescape(re.sub(r'<[^>]*>', '', str(s or ''))).split())

def published_date(s):
    """Preserve known date precision; don't invent day/month."""
    m = re.match(r'^(\d{4})(?:[-/ ]([A-Za-z]+|\d{1,2})(?:[-/ ](\d{1,2}))?)?', s or '')
    if not m:
        return clean(s)
    y, month, day = m.groups()
    if not month:
        return y
    mo = int(month) if month.isdigit() else MONTHS.get(month[:3].lower())
    if not mo or mo > 12:
        return y
    if not day:
        return f"{y}-{mo:02d}"
    try:
        return dt.date(int(y), mo, int(day)).isoformat()
    except ValueError:
        return f"{y}-{mo:02d}"

def topic_for(title):
    t = title.lower()
    groups = [
       ("Stem rust", ("stem rust", "black rust")),
       ("Stripe rust", ("stripe rust", "yellow rust")),
       ("Leaf rust", ("leaf rust", "brown rust")),
       ("Powdery mildew", ("powdery mildew",)),
       ("Fusarium head blight", ("fusarium head blight", "head blight")),
       ("Fusarium crown rot", ("crown rot",)),
       ("Septoria tritici blotch", ("septoria", "zymoseptoria")),
       ("Wheat blast", ("wheat blast",)),
    ]
    found = [label for label, terms in groups if any(w in t for w in terms)]
    return "; ".join(found) if found else "Wheat disease research"

def metadata(pmid, record):
    title = clean(record.get("title"))
    journal = clean(record.get("fulljournalname") or record.get("source"))
    published = published_date(record.get("epubdate") or record.get("pubdate") or "")
    if not title or not journal or not published:
        raise ValueError(f"Missing required PubMed metadata for PMID {pmid}")
    return dict(pmid=pmid, title=title, authors=", ".join(
        clean(x.get("name")) for x in record.get("authors", []) if x.get("name")),
        journal=journal, published=published,
        url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
        topic=topic_for(title), summary_en="", summary_zh="",
        review_status="pending_review")

class Eutils:
    def __init__(self, email):
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            raise ValueError("Set NCBI_EMAIL to a valid, authorized developer/project contact.")
        self.email = email
        self.last = 0.0

    def get(self, endpoint, **params):
        params.update(tool="RGW-literature", email=self.email, retmode="json")
        for attempt in range(4):
            time.sleep(max(0, 0.5 - (time.monotonic() - self.last)))
            self.last = time.monotonic()
            request = urllib.request.Request(BASE + endpoint + "?" + urllib.parse.urlencode(params),
                         headers={"User-Agent": "RGW-literature/1.0", "Accept": "application/json"})
            try:
                with urllib.request.urlopen(request, timeout=60) as response:
                    obj = json.load(response)
                if not isinstance(obj, dict) or obj.get("error") or obj.get("ERROR"):
                    raise ValueError("NCBI returned an error payload")
                return obj
            except (urllib.error.URLError, TimeoutError, ValueError) as exc:
                if attempt == 3:
                    # Avoid printing contact email in URL-bearing errors.
                    raise RuntimeError(f"NCBI {endpoint} failed after retries: {type(exc).__name__}") from None
                time.sleep(2 ** attempt)

def search(client, days, today):
    # Entry date (EDAT) catches delayed indexing. Rolling overlap prevents
    # a missed weekly run losing entries. Publication date excludes future records.
    since = today - dt.timedelta(days=days)
    date_query = f'({QUERY}) AND ("{since:%Y/%m/%d}"[edat] : "{today:%Y/%m/%d}"[edat])'
    result = client.get("esearch.fcgi", db="pubmed", term=date_query, retmax=10000)["esearchresult"]
    if result.get("errorlist"):
        raise ValueError("PubMed ESearch reported query errors")
    ids = list(dict.fromkeys(map(str,result["idlist"])))
    count = int(result["count"])
    if count != len(ids):
        raise ValueError(f"Search did not return all PMIDs ({len(ids)}/{count}); narrow date interval")
    return ids

def read_archive(path):
    if not path.exists():
        return {"query": QUERY, "updated_at": "", "articles": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data.get("articles"), list):
        raise ValueError("Invalid archive: articles must be a list")
    seen = set()
    for a in data["articles"]:
        pmid = str(a.get("pmid", ""))
        if not pmid.isdigit() or pmid in seen or not all(k in a for k in FIELDS):
            raise ValueError(f"Invalid or duplicate archive record {pmid}")
        seen.add(pmid)
    return data

def merge(data, incoming, today):
    # Keep prior curated records byte-for-byte at JSON value level. New only.
    seen = {str(a["pmid"]) for a in data["articles"]}
    new = []
    for a in incoming:
        pmid = str(a["pmid"])
        if pmid not in seen:
            new.append(a)
            seen.add(pmid)
    if not new:
        return data, 0
    result = dict(data, query=QUERY, updated_at=today.isoformat(),
                  articles=sorted(data["articles"] + new,
                      key=lambda a: (a["published"], int(a["pmid"])), reverse=True))
    return result, len(new)

def atomic_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
            tmp = Path(f.name)
            json.dump(obj, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, path)
    finally:
        if tmp and tmp.exists():
            tmp.unlink()

def run(path, days, email):
    today = dt.datetime.now(dt.timezone.utc).date()
    data = read_archive(path)
    client = Eutils(email)
    ids = search(client, days, today)
    known = {str(a["pmid"]) for a in data["articles"]}
    unseen = [p for p in ids if p not in known]
    incoming = []
    for i in range(0, len(unseen), 100):
        batch = unseen[i:i+100]
        payload = client.get("esummary.fcgi", db="pubmed", id=",".join(batch))["result"]
        if set(map(str,payload["uids"])) != set(batch):
            raise ValueError("ESummary did not return the full requested batch")
        for pmid in batch:
            incoming.append(metadata(pmid, payload[pmid]))
    updated, count = merge(data, incoming, today)
    if count:
        atomic_json(path, updated)
    print(f"Matched {len(ids)} indexed PMIDs; {count} new; {len(updated['articles'])} archived.")
    return count

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("literature.json"))
    parser.add_argument("--days", type=int, default=84)
    args = parser.parse_args()
    if not 7 <= args.days <= 365:
        parser.error("--days must be between 7 and 365")
    run(args.output, args.days, os.environ.get("NCBI_EMAIL", ""))

if __name__ == "__main__":
    main()

