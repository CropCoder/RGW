#!/usr/bin/env python3
"""Regenerate static RGW data from curated rows and bibliographic metadata."""
import csv, json, re
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
required={'gene','disease','chromosome','protein','donor','year','link','evidence'}
record_types={'cloned_locus','functional_necessity','functional_assay','natural_variant','resistant_s_allele'}
with (root/'curation.psv').open(encoding='utf-8') as source:
    raw=list(csv.DictReader(source,delimiter='|'))
metadata=json.loads((root/'reference_metadata.json').read_text(encoding='utf-8')) if (root/'reference_metadata.json').exists() else {}
def reference(url, year=None, primary=False):
    m=metadata.get(url,{})
    ref={'title':m.get('title') or ('Primary study (bibliographic title pending)' if primary else 'Related study (bibliographic title pending)'),
         'year':m.get('year',year),'link':url,'metadata_status':m.get('metadata_status','pending')}
    if m.get('pmid'):ref['pmid']=m['pmid']
    return ref
records=[]
for row in raw:
    assert required.issubset(row) and None not in row and all(v is not None for v in row.values()),row
    year=int(row['year'])
    assert 1900<year<=2100 and row['link'].startswith('https://'),row
    ref=reference(row['link'],year,True)
    refs=[ref]
    for url in re.findall(r'https://[^\s;]+',row['evidence']):
        url=url.rstrip('.,)')
        if url!=row['link'] and url not in [r['link'] for r in refs]:refs.append(reference(url))
    typ=row.get('record_type') or 'cloned_locus'
    assert typ in record_types,typ
    diseases=list(dict.fromkeys(x.strip() for x in row['disease'].split(';') if x.strip()))
    assert diseases and row['gene'] and row['chromosome'] and row['protein'],row
    records.append({'gene':row['gene'],'disease':diseases,'chromosome':row['chromosome'],'protein':row['protein'],
       'donor':None if row['donor'] in ('','Unknown') else row['donor'],'evidence':row['evidence'],
       'reference':ref,'references':refs,'year':year,'record_type':typ,
       'locus_group':row.get('locus_group') or row['gene'],'aliases':row.get('aliases',''),
       'gene_id':row.get('gene_id',''),'sequence_accessions':row.get('sequence_accessions',''),
       'audit_note':row.get('audit_note','')})
assert len({r['gene'] for r in records})==len(records),'Duplicate record'
records.sort(key=lambda r:(r['year'],r['gene'].casefold()))
serialized=json.dumps(records,ensure_ascii=False,indent=2)
(root/'genes.json').write_text(serialized+'\n',encoding='utf-8')
(root/'data.js').write_text('window.RGW_GENES = '+serialized+';\n',encoding='utf-8')
with (root/'genes.tsv').open('w',encoding='utf-8',newline='') as out:
    w=csv.writer(out,delimiter='\t')
    w.writerow(['gene','disease','chromosome','protein','donor','year','record_type','locus_group','aliases','gene_id','sequence_accessions','primary_reference','primary_title','additional_references','evidence','audit_note'])
    for r in records:w.writerow([r['gene'],'; '.join(r['disease']),r['chromosome'],r['protein'],r['donor'] or '',r['year'],r['record_type'],r['locus_group'],r['aliases'],r['gene_id'],r['sequence_accessions'],r['reference']['link'],r['reference']['title'],'; '.join(x['link'] for x in r['references'][1:]),r['evidence'],r['audit_note']])
print(len(records),'records',Counter(d for r in records for d in r['disease']),Counter(r['record_type'] for r in records))

# Keep concrete gene detail paths synchronized with each data rebuild.
import subprocess, sys
subprocess.run([sys.executable, str(root / 'generate-gene-pages.py')], check=True)
