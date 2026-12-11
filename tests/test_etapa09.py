import csv, json, re, unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
R=Path(__file__).resolve().parents[1]
E=R/'legacy-evidence'
def rows(name):
 with (E/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=';'))
class Etapa09(unittest.TestCase):
 def test_alias_count_and_hash(self):
  a=rows('asp_alias_context_v9.csv');self.assertEqual(len(a),26);self.assertTrue(all(x['hash_match']=='True' for x in a))
 def test_alias_counts(self):
  for a in rows('asp_alias_context_v9.csv'):
   self.assertEqual(int(a['static_refs']),sum(int(a[k]) for k in ('missing_at_alias','different_target','same_target')))
 def test_secure_path_missing(self):
  a=rows('asp_alias_context_v9.csv');self.assertEqual(sum(int(x['missing_at_alias'])>0 for x in a),14)
 def test_methods(self):
  a=rows('il_bd_v9.csv');self.assertEqual(len(a),98);self.assertEqual(len({(x['dll'],x['class'],x['method']) for x in a}),98)
 def test_proc_names(self):
  a=rows('il_bd_v9.csv');names={v for r in a for v in r['procedure_strings'].split(',') if v};self.assertEqual(len(names),12)
 def test_semantics(self):self.assertEqual(len(rows('dicionario_semantico_v9.csv')),66)
 def test_registration_schema(self):
  d=json.loads((R/'contracts/openapi.json').read_text());s=d['paths']['/api/v1/players']['post']['requestBody']['content']['application/json']['schema'];v=Draft202012Validator(s,format_checker=FormatChecker());self.assertTrue(v.is_valid({'registrationKey':'30000000-0000-4000-8000-000000000001','publicAlias':'DEMO-1'}));self.assertFalse(v.is_valid({'registrationKey':'x','publicAlias':'Pessoa'}))
 def test_registration_constraint(self):self.assertIn('UNIQUE(registration_key)',(R/'db/migrations/002_identity_lab.sql').read_text())
 def test_parameterized_insert(self):self.assertIn('VALUES ($1,true,$2) ON CONFLICT (registration_key) DO NOTHING',(R/'src/LotoGames.Api/Infrastructure/PostgresLabStore.cs').read_text())
 def test_seed_only_synthetic(self):self.assertIn("'DEMO-Jogador',true",(R/'db/migrations/003_demo_seed.sql').read_text())
 def test_api_no_financial_commands(self):
  d=json.loads((R/'contracts/openapi.json').read_text());self.assertEqual({p for p,v in d['paths'].items() if 'post' in v},{'/api/v1/players','/api/v1/auth/login','/api/v1/auth/logout','/api/v1/catalog/versions','/api/v1/catalog/versions/{id}/transition'})
 def test_swf_manifest(self):
  a=rows('swf_inventory_v9.csv');self.assertEqual(len(a),79);self.assertEqual(len({x['git_blob_sha'] for x in a}),78);self.assertEqual(sum(x['status']=='direct_etapa09' for x in a),55);self.assertEqual(sum(x['status']=='equivalent_hash' for x in a),1)
 def test_git_tree_fingerprints(self):
  def fnv(s):
   h=14695981039346656037
   for c in s.encode('ascii'):h=((h^c)*1099511628211)&((1<<64)-1)
   return f'{h:016x}'
  self.assertEqual(fnv('\n'.join(sorted(x['path'] for x in rows('inventario_asp.csv')))),'8680137f78ec62d5')
  self.assertEqual(fnv('\n'.join(sorted('|'.join(x[k] for k in ['path','git_blob_sha','bytes']) for x in rows('swf_inventory_v9.csv')))),'7c3ec947658e89c2')
 def test_previous_fixture_regression(self):
  old=json.loads((E/'previous/demo_etapa08.json').read_text());new=json.loads((R/'src/LotoGames.Api/Fixtures/demo.json').read_text());self.assertEqual({k:new[k] for k in old},old)
 def test_previous_read_contracts_regression(self):
  old=json.loads((E/'previous/openapi_etapa08.json').read_text());new=json.loads((R/'contracts/openapi.json').read_text())
  for path in old['paths']:
   a=old['paths'][path]['get']['responses']['200']['content']['application/json'];b=new['paths'][path]['get']['responses']['200']['content']['application/json'];self.assertEqual(a['example'],b['example']);Draft202012Validator(b['schema']).validate(a['example'])
 def test_previous_semantic_entries_preserved(self):self.assertEqual(rows('dicionario_semantico_v9.csv')[:46],rows('dicionario_semantico.csv'))
