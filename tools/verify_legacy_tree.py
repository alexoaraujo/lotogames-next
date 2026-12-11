"""Verify a LOCAL lotogames directory against the pinned inventory; never executes legacy code."""
import argparse,csv,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def rows(name):
 with (R/'legacy-evidence'/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=';'))
def sha(data):return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()
def run(root):
 errors=[];totals={}
 for suffix,manifest in [('asp','inventario_asp.csv'),('swf','swf_inventory_v9.csv')]:
  expected={r['path']:r for r in rows(manifest)};actual={p.relative_to(root).as_posix():p for p in root.rglob('*') if p.is_file() and p.suffix.lower()=='.'+suffix}
  for p in sorted(expected.keys()-actual.keys()):errors.append([suffix,p,'missing'])
  for p in sorted(actual.keys()-expected.keys()):errors.append([suffix,p,'unexpected'])
  hashes={p:sha(f.read_bytes()) for p,f in actual.items()}
  for p in expected.keys()&actual.keys():
   r=expected[p];h=r.get('git_blob_sha') or r.get('sha');
   if h and h!=hashes[p]:errors.append([suffix,p,'hash differs'])
   if r.get('equivalent_to') and hashes.get(r['equivalent_to'])!=hashes[p]:errors.append([suffix,p,'alias differs'])
  totals[suffix]={'files':len(actual),'unique_blobs':len(set(hashes.values()))}
 return {'totals':totals,'errors':errors}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('legacy_root',type=Path);a=p.parse_args();result=run(a.legacy_root);print(json.dumps(result,indent=2,ensure_ascii=False));raise SystemExit(bool(result['errors']))
