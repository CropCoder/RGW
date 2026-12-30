#!/usr/bin/env python3
"""Refresh public aggregate visit counts for seven completed UTC days.
No API key. Public counter access must be enabled in the site settings.
"""
from __future__ import annotations
import argparse, datetime as dt, json, pathlib, re, time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SITE_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
def parse_count(value):
    if isinstance(value, bool):
        raise ValueError("not a count")
    if isinstance(value, int) and value >= 0:
        return value
    if isinstance(value, str) and re.fullmatch(r"\d+(?:[,\u00a0\u202f ]\d{3})*", value.strip()):
        return int(re.sub(r"[^0-9]", "", value))
    raise ValueError("invalid public counter value")

def fetch_count(site, date):
    q = urlencode({"start": date, "end": date})
    url = f"https://{site}.goatcounter.com/counter/TOTAL.json?{q}"
    with urlopen(Request(url, headers={"Accept": "application/json", "User-Agent": "RGW-traffic/1.0"}), timeout=25) as r:
        payload = json.load(r)
    return parse_count(payload["count"])

def refresh(path, today=None, fetch=fetch_count, pause=time.sleep):
    cfg = json.loads(path.read_text(encoding="utf-8"))
    site = cfg.get("site_code")
    if not cfg.get("configured") or not isinstance(site, str) or not SITE_RE.fullmatch(site):
        raise ValueError("GoatCounter site is not configured")
    today = today or dt.datetime.now(dt.timezone.utc).date()
    days = []
    for diff in range(7, 0, -1):
        date = (today - dt.timedelta(days=diff)).isoformat()
        days.append({"date": date, "views": fetch(site, date)})
        if diff > 1:
            pause(0.4)
    cfg.update(days=days, updated_at=today.isoformat(), source="GoatCounter", metric="visits", timezone="UTC")
    # All seven requests must succeed. Preserve the previous confirmed snapshot on error.
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    tmp.replace(path)
    return cfg

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file",type=pathlib.Path,default=pathlib.Path("traffic.json"))
    args=parser.parse_args()
    print(json.dumps(refresh(args.file),ensure_ascii=False))
