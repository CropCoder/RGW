#!/usr/bin/env python3
"""Generate concrete static RGW gene pages from genes.json.

Older slug paths are deliberately retained; the shared detail script reports
when a record has been renamed or removed from the current data.
"""
from pathlib import Path
import json, re, html
ROOT = Path(__file__).resolve().parent
GENES = ROOT / "genes"
def slug(gene):
    return re.sub(r"[^a-z0-9]+", "-", gene.lower()).strip("-")
def build():
    rows = json.loads((ROOT / "genes.json").read_text(encoding="utf-8"))
    template = (GENES / "detail-template.html").read_text(encoding="utf-8")
    seen = {}
    for row in rows:
        gene = row["gene"]
        key = slug(gene)
        if not key or key in seen:
            raise ValueError(f"Gene slug collision or empty slug: {gene!r} / {seen.get(key)!r}")
        seen[key] = gene
    for key, gene in seen.items():
        path = GENES / key / "index.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        page = template.replace("{{GENE}}", html.escape(gene, quote=True)).replace("{{SLUG}}", key)
        path.write_text(page, encoding="utf-8")
    print(f"Generated {len(seen)} unique static gene pages")
if __name__ == "__main__":
    build()
