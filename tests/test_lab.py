import unittest, csv, json, re, base64
from pathlib import Path
from jsonschema import Draft202012Validator
from tools.reconcile import mapped_id, profile, check_journal, fingerprint
from tools.inspect_swf import inspect
R=Path(__file__).resolve().parents[1]
class Lab(unittest.TestCase):
 def test_inventory_count(self):
  with (R/'legacy-evidence/inventario_asp.csv').open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f,delimiter=';'))
  self.assertEqual(len(rows),238); self.assertEqual(len({r['path'] for r in rows}),238)
 def test_alias_targets(self):
  with (R/'legacy-evidence/inventario_asp.csv').open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f,delimiter=';'))
  d={r['path']:r for r in rows}; aliases=[r for r in rows if r['status']=='equivalente_hash'];self.assertEqual(len(aliases),26)
  for r in aliases: self.assertIn(r['equivalent_to'],d);self.assertNotEqual(d[r['equivalent_to']]['status'],'equivalente_hash')
 def test_new_asp(self):self.assertEqual(len((R/'legacy-evidence/asp_novos.tsv').read_text().splitlines()),89)
 def test_loaders(self):
  for line in (R/'legacy-evidence/loaders_input.txt').read_text().splitlines():
   path,h,b=line.split('|');self.assertEqual(inspect(base64.b64decode(b))['git_blob_sha'],h)
 def test_bad_swf(self):
  with self.assertRaises(ValueError):inspect(b'123')
 def test_stable_id(self):self.assertEqual(mapped_id('A','JOGADOR','1'),mapped_id('A','JOGADOR','1'))
 def test_origins_separated(self):self.assertNotEqual(mapped_id('A','JOGADOR','1'),mapped_id('B','JOGADOR','1'))
 def test_table_separated(self):self.assertNotEqual(mapped_id('A','JOGADOR','1'),mapped_id('A','JOGO','1'))
 def test_empty_key(self):
  with self.assertRaises(ValueError):mapped_id('A','JOGADOR','')
 def test_duplicates(self):self.assertEqual(profile([{'id':1},{'id':1},{'id':None}],'id'),{'rows':3,'null_keys':1,'duplicate_keys':['1']})
 def test_fingerprint(self):self.assertEqual(fingerprint({'a':1,'b':2}),fingerprint({'b':2,'a':1}))
 def test_balanced(self):self.assertTrue(check_journal([{'unit':'BRL','amount':'0.10'},{'unit':'BRL','amount':'-0.10'}]))
 def test_unbalanced(self):self.assertFalse(check_journal([{'unit':'BRL','amount':'0.10'},{'unit':'BRL','amount':'-0.11'}]))
 def test_no_mixed_units(self):self.assertFalse(check_journal([{'unit':'CREDIT','amount':1},{'unit':'BRL','amount':-1}]))
 def test_no_fractional_credits(self):self.assertFalse(check_journal([{'unit':'CREDIT','amount':'0.5'},{'unit':'CREDIT','amount':'-0.5'}]))
 def test_no_fractional_promo(self):self.assertFalse(check_journal([{'unit':'PROMO_CREDIT','amount':'0.1'},{'unit':'PROMO_CREDIT','amount':'-0.1'}]))
 def test_nan(self):self.assertFalse(check_journal([{'unit':'BRL','amount':'NaN'},{'unit':'BRL','amount':1}]))
 def test_single_entry(self):self.assertFalse(check_journal([{'unit':'BRL','amount':0}]))
 def test_four_decimals(self):self.assertFalse(check_journal([{'unit':'BRL','amount':'0.00001'},{'unit':'BRL','amount':'-0.00001'}]))
 def test_openapi_matches_routes(self):
  doc=json.loads((R/'contracts/openapi.json').read_text()); code=(R/'src/LotoGames.Api/Program.cs').read_text();self.assertEqual({(m.lower(),p) for m,p in re.findall(r'Map(Get|Post|Put)\("([^"]+)"',code)},{(m,p) for p,v in doc['paths'].items() for m in v})
 def test_contract_fixtures(self):
  doc=json.loads((R/'contracts/openapi.json').read_text()); fixture=json.loads((R/'src/LotoGames.Api/Fixtures/demo.json').read_text())
  for p,v in doc['paths'].items():
   if 'get' not in v or 'example' not in v['get']['responses']['200']['content']['application/json']:continue
   x=v['get']['responses']['200']['content']['application/json'];Draft202012Validator.check_schema(x['schema']); Draft202012Validator(x['schema']).validate(x['example']);
   if p!='/health':self.assertEqual(x['example'],fixture[p.rsplit('/',1)[1]])
 def test_soap_count(self):
  with (R/'legacy-evidence/contratos_soap.csv').open(encoding='utf-8-sig') as f:self.assertEqual(len(list(csv.DictReader(f,delimiter=';'))),31)
 def test_semantic_count(self):
  with (R/'legacy-evidence/dicionario_semantico.csv').open(encoding='utf-8-sig') as f:self.assertEqual(len(list(csv.DictReader(f,delimiter=';'))),46)
if __name__=='__main__':unittest.main()
