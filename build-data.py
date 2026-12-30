#!/usr/bin/env python3
"""Rebuild portable dataset from manually curated source with no dependencies."""
import csv, json, re
from pathlib import Path
from collections import Counter
root = Path(__file__).resolve().parent
with (root/'curation.psv').open() as source:
    raw=list(csv.DictReader(source, delimiter='|'))
records=[]
for row in raw:
    assert set(row) == {'gene','disease','chromosome','protein','donor','year','link','evidence'} and all(v is not None for v in row.values()), row
    year=int(row['year'])
    assert 1900 < year <= 2026 and row['link'].startswith('https://'), row
    ref={"title":f"Primary cloning study ({year})","year":year,"link":row['link']}
    refs=[ref]
    for url in re.findall(r'https://[^\s;]+',row['evidence']):
        url=url.rstrip('.,)')
        if url != row['link'] and url not in [r['link'] for r in refs]:
            refs.append({"title":"Related primary study / correction","year":None,"link":url})
    evidence=row['evidence']
    records.append({"gene":row['gene'],"disease":row['disease'].split(';'),"chromosome":row['chromosome'],"protein":row['protein'],"donor":None if row['donor'] in ('','Unknown') else row['donor'],"evidence":evidence,"reference":ref,"references":refs,"year":year})
assert len({r['gene'] for r in records}) == len(records), 'Duplicate record'
records.sort(key=lambda r:(r['year'],r['gene'].casefold()))
serialized=json.dumps(records,ensure_ascii=False,indent=2)
(root/'genes.json').write_text(serialized+'\n')
(root/'data.js').write_text('window.RGW_GENES = '+serialized+';\n')
with (root/'genes.tsv').open('w',newline='') as out:
    w=csv.writer(out,delimiter='\t')
    w.writerow(['gene','disease','chromosome','protein','donor','year','primary_reference','additional_references','evidence'])
    for r in records:
        w.writerow([r['gene'],'; '.join(r['disease']),r['chromosome'],r['protein'],r['donor'] or '',r['year'],r['reference']['link'],'; '.join(x['link'] for x in r['references'][1:]),r['evidence']])
print(len(records),'records',Counter(d for r in records for d in r['disease']))
