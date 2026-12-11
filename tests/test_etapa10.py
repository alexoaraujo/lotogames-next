import base64,csv,json,re,struct,unittest
from pathlib import Path
from jsonschema import Draft202012Validator
from tools.inspect_avm1 import inspect,scan_actions
R=Path(__file__).resolve().parents[1];E=R/'legacy-evidence'
def rows(name,delimiter=';'):
 with (E/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=delimiter))
def func(name,args,body,opcode=0x9b):
 enc=lambda s:s.encode()+b'\0'
 header=enc(name)+struct.pack('<H',len(args))
 if opcode==0x8e:header+=b'\x02\x00\x00'
 for a in args:header+=(b'\x00' if opcode==0x8e else b'')+enc(a)
 header+=struct.pack('<H',len(body));return bytes([opcode])+struct.pack('<H',len(header))+header+body
class Etapa10(unittest.TestCase):
 def test_map_all_tables(self):
  a=rows('mapa_tabelas_v10.csv');self.assertEqual(len(a),282);self.assertEqual(len({(x['origem'],x['tabela']) for x in a}),282);self.assertEqual(sum(x['origem']=='Projeto_Auditoria' for x in a),177);self.assertEqual(sum(x['origem']=='Projeto_VideoBingo' for x in a),105);self.assertTrue(all(x['importacao']=='BLOQUEADO' for x in a))
 def test_field_mapping(self):
  a=rows('mapa_campos_v10.csv');self.assertEqual(len(a),135);self.assertEqual(len({(x['origem'],x['tabela'],x['coluna']) for x in a}),135);tables={(x['origem'],x['tabela']) for x in rows('mapa_tabelas_v10.csv')};self.assertTrue(all((x['origem'],x['tabela']) in tables for x in a))
 def test_credentials_excluded(self):
  a=rows('mapa_campos_v10.csv');self.assertTrue(all(x['destino_proposto']=='nenhum' and x['status']=='excluir' for x in a if x['coluna'] in ('SENHA','SENHAOLD','LEMBRETE','Validacao')))
 def test_semantic_increment(self):
  a=rows('dicionario_semantico_v10.csv');self.assertEqual(len(a),94);self.assertEqual(a[:66],rows('dicionario_semantico_v9.csv'))
 def test_avm1_evidence(self):
  a=rows('avm1_functions_v10.tsv','\t');self.assertEqual(len(a),4);self.assertEqual(sum(int(x['functions']) for x in a),1067);self.assertEqual(sum(int(x['actions']) for x in a),53292);self.assertEqual(sum(int(x['nested']) for x in a),29);manifest={x['path']:x['git_blob_sha'] for x in rows('swf_inventory_v9.csv')};self.assertTrue(all(manifest[x['path']]==x['git_sha'] for x in a))
 def test_domain_functions(self):self.assertEqual(len(rows('avm1_domain_functions_v10.tsv','\t')),68)
 def test_avm1_nested(self):
  b=func('outer',['p'],func('inner',['q'],b'\x17\x00',0x8e)+b'\x00')+b'\x00';f,c=scan_actions(b,8);self.assertEqual([(x['name'],x['args'],x['depth']) for x in f],[('outer',['p'],0),('inner',['q'],1)]);self.assertEqual(c[0x17],1)
 def test_avm1_bad_function(self):
  with self.assertRaises(ValueError):scan_actions(func('bad',[],b'\x17\x00')[:-1])
 def test_real_loader_reinspection(self):
  a=(E/'loaders_input.txt').read_text().splitlines();self.assertEqual(len(a),11)
  for line in a:
   p,h,b=line.split('|');result=inspect(base64.b64decode(b));self.assertEqual(result['git_blob_sha'],h);self.assertEqual(result['errors'],[])
 def test_openapi_security(self):
  d=json.loads((R/'contracts/openapi.json').read_text());self.assertEqual(d['security'],[{'labBearer':[]}]);self.assertEqual(d['paths']['/health']['get']['security'],[]);self.assertEqual(d['paths']['/api/v1/auth/login']['post']['security'],[]);self.assertEqual(d['paths']['/api/v1/catalog/versions']['post']['x-roles'],['admin'])
  self.assertEqual(sum(len(v) for v in d['paths'].values()),21)
 def test_schemas(self):
  d=json.loads((R/'contracts/openapi.json').read_text());
  for v in d['paths'].values():
   for op in v.values():
    for response in op['responses'].values():
     for content in response.get('content',{}).values():Draft202012Validator.check_schema(content['schema'])
    for content in op.get('requestBody',{}).get('content',{}).values():Draft202012Validator.check_schema(content['schema'])
 def test_no_production_auth(self):
  s=(R/'src/LotoGames.Api/Modules/Security/LabAuth.cs').read_text();self.assertIn('RandomNumberGenerator.GetBytes(32)',s);self.assertIn('SHA256.HashData',s);self.assertIn('now.AddMinutes(15)',s);self.assertIn('PasswordHasher<LabPrincipal>',s)
 def test_profile_scope_revision(self):
  s=(R/'src/LotoGames.Api/Application/LabQueries.cs').read_text();self.assertIn('WHERE subject=$1 AND revision=$3',s);self.assertIn('revision=revision+1',s);self.assertIn('ON CONFLICT(game_type_id,version) DO NOTHING',s)
 def test_decimal_output(self):
  s=(R/'src/LotoGames.Api/Application/LabQueries.cs').read_text();self.assertIn('e.amount::text',s);self.assertIn('balance::text',s)
 def test_draft_only(self):
  s=(R/'src/LotoGames.Api/Application/LabQueries.cs').read_text();self.assertIn("'draft' FROM catalog.game_type",s);self.assertNotIn('INSERT INTO accounting.',s);self.assertNotIn('INSERT INTO games.',s)
 def test_migration_chain(self):
  a=sorted((R/'db/migrations').glob('*.sql'));self.assertEqual([x.name[:3] for x in a[:4]],['001','002','003','004']);s=a[3].read_text();self.assertIn('BEGIN;',s);self.assertIn('COMMIT;',s);self.assertIn('CREATE TABLE identity.lab_profile',s);self.assertIn('CREATE TABLE catalog.lab_version_note',s)
 def test_requirements_and_adr_review(self):
  s=(R/'docs/etapa10_aceite.md').read_text();self.assertEqual(len(set(re.findall(r'\| RF-\d{3} \|',s))),20);self.assertEqual(len(set(re.findall(r'\| RNF-\d{3} \|',s))),12);self.assertEqual(len(set(re.findall(r'\| ADR-\d{3} \|',s))),12)
