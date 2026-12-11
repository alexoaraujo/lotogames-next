"""Validate synthetic-only player CSV, emit SQL for a dedicated lab; never connects to a database."""
import argparse,csv,hashlib,json,re,sys
from pathlib import Path
FIELDS=['legacy_id','alias']

def stage(path):
    raw=path.read_bytes()
    if len(raw)>1_000_000: raise ValueError('arquivo acima do limite')
    import io
    reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline=''))
    if reader.fieldnames!=FIELDS: raise ValueError('apenas legacy_id,alias são aceitos')
    rows=[];seen=set()
    for n,r in enumerate(reader,1):
        if None in r or not all(isinstance(r.get(k),str) for k in FIELDS):raise ValueError('estrutura inválida')
        i,a=r['legacy_id'],r['alias']
        if not re.fullmatch(r'DEMO-[0-9]{1,12}',i) or not re.fullmatch(r'DEMO-[A-Za-z0-9_-]{1,40}',a):raise ValueError(f'linha {n} não sintética')
        if i in seen:raise ValueError(f'chave repetida na linha {n}')
        seen.add(i);h=hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':')).encode()).hexdigest();rows.append((n,i,a,h))
    if not rows:raise ValueError('lote vazio')
    digest=hashlib.sha256(raw).hexdigest()
    # Every interpolated value is either an integer, hex digest or strict ASCII allowlist.
    values=',\n'.join(f"({n},'{i}','{a}','{h}')" for n,i,a,h in rows)
    sql=f"""BEGIN;
DO $$ BEGIN IF current_database()<>'loto_audit' THEN RAISE EXCEPTION 'Banco incorreto'; END IF; END $$;
INSERT INTO migration.batch(source_system,snapshot_sha256,state) VALUES('SYNTHETIC_ETAPA11','{digest}','staged') ON CONFLICT(source_system,snapshot_sha256) DO NOTHING;
INSERT INTO migration.synthetic_stage(batch_id,source_table,row_number,legacy_id,alias,row_hash)
SELECT b.id,'JOGADOR',v.n,v.i,v.a,v.h FROM migration.batch b CROSS JOIN (VALUES\n{values}\n) AS v(n,i,a,h)
WHERE b.source_system='SYNTHETIC_ETAPA11' AND b.snapshot_sha256='{digest}' AND b.state='staged'
ON CONFLICT(batch_id,source_table,row_number) DO NOTHING;
COMMIT;
"""
    return sql, {'rows':len(rows),'sha256':digest,'source':'SYNTHETIC_ETAPA11'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args();sql,manifest=stage(a.input);a.output.write_text(sql,encoding='utf-8');print(json.dumps(manifest))
