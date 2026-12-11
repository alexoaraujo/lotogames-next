"""Build a complete candidate mapping from the two original SQL Server DDL exports.
No data rows, credentials or automatic import. Preserve explicit Etapa 10 mappings.
"""
import argparse,csv,re
from pathlib import Path
TABLE=re.compile(r'^\s*CREATE\s+TABLE\s+\[dbo\]\.\[([^\]]+)\]\s*\(',re.I)
COLUMN=re.compile(r'^\s*\[([^\]]+)\]\s+\[([^\]]+)\]\s*(\([^)]*\))?\s*(NOT\s+NULL|NULL)\s*,?\s*$',re.I)

def decode(path):
    b=path.read_bytes()
    if b.startswith((b'\xff\xfe',b'\xfe\xff')):return b.decode('utf-16')
    try:return b.decode('utf-8-sig')
    except UnicodeDecodeError:return b.decode('cp1252')

def parse(text,origin):
    table=None;order=0;rows=[]
    for line,raw in enumerate(text.splitlines(),1):
        m=TABLE.match(raw)
        if m:table=m.group(1);order=0;continue
        if table and raw.lstrip().startswith(')'):table=None;continue
        if not table:continue
        m=COLUMN.match(raw)
        if not m:
            if raw.lstrip().startswith('['):raise ValueError(f'unparsed column {origin}:{line}')
            continue
        name,typ,size,nullable=m.groups();order+=1;rows.append(dict(origem=origin,tabela=table,ordem=order,coluna=name,tipo_sql=typ+(size or ''),aceita_null='Não' if nullable.upper().startswith('NOT') else 'Sim',linha=line))
    return rows

def candidate(col,typ):
    f=col.casefold();t=typ.casefold()
    if re.fullmatch(r'senha(?:old)?|lembrete|validacao|cpf(?:_cnpj)?|rg(?:_orgao)?|email|nome|endereco|complemento|bairro|cidade|estado|cep|ddd|telefone|banco|agencia|conta|correntista|titular|ip|dt_nasc',f):return 'excluir/revisar','campo potencialmente pessoal ou credencial'
    if re.match(r'cd_|id_|chave',f):return 'revisar_chave','identificador candidato; sem unicidade certificada'
    if re.match(r'dt_|hr_',f) or re.match(r'(small)?datetime',t):return 'revisar_data','fuso e significado não certificados'
    if re.match(r'money|smallmoney|numeric|decimal|float|real',t):return 'revisar_unidade','unidade e precisão devem ser confirmadas'
    if re.match(r'fl_|status|situacao|tipo',f):return 'revisar_estado','enumeração histórica não presumida'
    return 'pendente','sem interpretação comprovada'

def enrich(rows,explicit):
    index={(x['origem'].casefold(),x['tabela'].casefold(),x['coluna'].casefold()):x for x in explicit}
    out=[];matched=set()
    for x in rows:
        k=tuple(x[f].casefold() for f in ('origem','tabela','coluna'));v=index.get(k)
        if v:matched.add(k);result={'destino_proposto':v['destino_proposto'],'regra':v['regra'],'status':v['status'],'fonte_regra':'mapa_etapa10'}
        else:
            status,regra=candidate(x['coluna'],x['tipo_sql']);result={'destino_proposto':'não aprovado','regra':regra,'status':status,'fonte_regra':'heurística'}
        out.append({**x,**result,'importacao':'BLOQUEADO'})
    if set(index)-matched:raise ValueError(f'{len(set(index)-matched)} regras explícitas sem correspondência; revisar a origem')
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('bingo',type=Path);p.add_argument('videobingo',type=Path);p.add_argument('output',type=Path);p.add_argument('--rules',type=Path,default=Path(__file__).resolve().parents[1]/'legacy-evidence/mapa_campos_v10.csv');a=p.parse_args()
    rows=parse(decode(a.bingo),'Projeto_Auditoria')+parse(decode(a.videobingo),'Projeto_VideoBingo')
    if len(rows)!=2058 or len({(x['origem'],x['tabela']) for x in rows})!=282:raise ValueError(f'baseline divergente: {len(rows)} colunas')
    with a.rules.open(encoding='utf-8-sig') as f:out=enrich(rows,list(csv.DictReader(f,delimiter=';')))
    with a.output.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(out[0]),delimiter=';');w.writeheader();w.writerows(out)
    print(f'{len(out)} colunas classificadas; nenhuma importação autorizada')
