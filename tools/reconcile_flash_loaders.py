"""Resolve observed AVM1 GetURL dependencies; preserve file and deployment contexts separately."""
import csv,json,posixpath
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'legacy-evidence'
def reconcile():
    with (E/'swf_inventory_v9.csv').open(encoding='utf-8-sig') as f:
        manifest={x['path']:x['git_blob_sha'] for x in csv.DictReader(f,delimiter=';')}
    fold={k.casefold():k for k in manifest};result=[]
    def match(p):
        if p in manifest:return 'exact',p
        if p.casefold() in fold:return 'case_only',fold[p.casefold()]
        return 'missing',''
    for name in ('flash_loaders.json','flash_loaders_v5.json'):
        for record in json.loads((E/name).read_text()):
            p=record['path'];assert manifest[p]==record['git_blob_sha']
            refs=record.get('geturl') or [a['strings'] for a in record.get('actions',[]) if a['opcode']=='0x83']
            for ref,level in refs:
                # Only observed relative SWF paths; no fetching or execution.
                if not ref.lower().endswith('.swf') or ':' in ref or ref.startswith('/'):continue
                file_status,file_dest=match(posixpath.normpath(posixpath.join(posixpath.dirname(p),ref)))
                deployed_status,deployed_dest=match(posixpath.normpath(posixpath.join(p.split('/')[0],ref)))
                result.append(dict(loader=p,sha=manifest[p],opcode='0x83',reference=ref,level=level,file_status=file_status,file_target=file_dest,root_status=deployed_status,root_target=deployed_dest))
    return result
if __name__=='__main__':
    rows=reconcile();p=E/'avm1_loader_context_v11.csv'
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';');w.writeheader();w.writerows(rows)
    from collections import Counter
    print(json.dumps({'loaders':len(set(r['loader'] for r in rows)),'references':len(rows),'file_context':Counter(r['file_status'] for r in rows),'deployment_root_hypothesis':Counter(r['root_status'] for r in rows)},ensure_ascii=False))
