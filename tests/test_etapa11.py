import csv,json,tempfile,unittest,hashlib,re
from pathlib import Path
from tools.stage_synthetic import stage
from jsonschema import Draft202012Validator
R=Path(__file__).resolve().parents[1]
class Etapa11(unittest.TestCase):
 def temp(self,txt):
  d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup);p=Path(d.name)/'x.csv';p.write_text(txt);return p
 def test_staging_fixture(self):
  sql,m=stage(R/'fixtures/synthetic_players.csv');self.assertEqual(m['rows'],3);self.assertEqual(sql,(R/'fixtures/synthetic_stage.sql').read_text());self.assertIn('ON CONFLICT',sql);self.assertNotIn('INSERT INTO identity.player',sql)
 def test_stage_duplicate(self):
  with self.assertRaises(ValueError):stage(self.temp('legacy_id,alias\nDEMO-1,DEMO-X\nDEMO-1,DEMO-Y\n'))
 def test_stage_extra_field(self):
  with self.assertRaises(ValueError):stage(self.temp('legacy_id,alias,email\nDEMO-1,DEMO-X,x@y.test\n'))
 def test_stage_not_synthetic(self):
  with self.assertRaises(ValueError):stage(self.temp('legacy_id,alias\n1,Pessoa\n'))
 def test_stage_injection_rejected(self):
  with self.assertRaises(ValueError):stage(self.temp("legacy_id,alias\nDEMO-1,DEMO-X'--\n"))
 def test_stage_empty(self):
  with self.assertRaises(ValueError):stage(self.temp('legacy_id,alias\n'))
 def test_original_migrations_unchanged(self):
  m=json.loads((R/'legacy-evidence/previous/validacao_etapa10.json').read_text())['sha256'];files=sorted((R/'db/migrations').glob('*.sql'));self.assertEqual([x.name[:3] for x in files],['001','002','003','004','005']);self.assertTrue(all(hashlib.sha256(p.read_bytes()).hexdigest()==m[str(p.relative_to(R))] for p in files[:4]))
 def test_governance_does_not_activate(self):
  s=(R/'db/migrations/005_lab_governance_staging.sql').read_text();self.assertIn("state='approved' AND revision=p_revision",s);self.assertIn("p_subject='auditor'",s);self.assertNotIn('UPDATE catalog.config_version',s);self.assertIn('REVOKE ALL ON FUNCTION',s)
 def test_resource_scope(self):
  s=(R/'src/LotoGames.Api/Application/LabQueries.cs').read_text();self.assertEqual(s.count('identity.lab_session_grant'),3);self.assertIn('g.subject=$2',s)
 def test_oidc_fail_closed_configuration(self):
  s=(R/'src/LotoGames.Api/Modules/Security/OidcLab.cs').read_text();self.assertIn('RequireHttpsMetadata=true',s);self.assertIn('ValidateAudience=true',s);self.assertIn('ValidateIssuer=true',s);self.assertIn('ValidTypes=new[]{"at+jwt"',s);self.assertIn('sub==admin',s)
 def test_telemetry_opt_in(self):
  s=(R/'src/LotoGames.Api/Modules/Telemetry/LabTelemetry.cs').read_text();self.assertIn('!uri.IsLoopback',s);self.assertIn('RoutePattern.RawText',s);self.assertNotIn('context.Request.Headers',s);self.assertNotIn('context.Request.Query',s)
 def test_review_contract(self):
  d=json.loads((R/'contracts/openapi.json').read_text());p=d['paths']['/api/v1/catalog/versions/{id}/transition']['post'];self.assertEqual(p['x-action-roles']['approve'],'auditor');v=Draft202012Validator(p['requestBody']['content']['application/json']['schema']);self.assertTrue(v.is_valid({'action':'publish_demo','revision':2}));self.assertFalse(v.is_valid({'action':'activate','revision':2}))
 def test_stage_security_guards(self):
  s=(R/'tools/neon_homologacao.sh').read_text();self.assertIn('verify-full',s);self.assertIn('Nonempty target',s);self.assertIn('loto_audit',s)
 def test_flash_context(self):
  from tools.reconcile_flash_loaders import reconcile
  a=reconcile();self.assertEqual(len({r['loader'] for r in a}),17);self.assertTrue(all(r['opcode']=='0x83' for r in a));self.assertTrue(any(r['file_status']=='missing' for r in a));self.assertTrue(any(r['root_status']=='exact' for r in a))
 def test_full_mapping_parser(self):
  from tools.map_all_columns import parse,enrich
  a=parse('CREATE TABLE [dbo].[Demo](\n [Cd_Ident] [int] NOT NULL,\n [Valor] [numeric](18,6) NULL,\n [Senha] [varchar](30) NULL\n) ON [PRIMARY]','db');self.assertEqual(len(a),3);self.assertEqual(a[1]['tipo_sql'],'numeric(18,6)');b=enrich(a,[]);self.assertEqual(b[2]['status'],'excluir/revisar');self.assertTrue(all(x['importacao']=='BLOQUEADO' for x in b))
 def test_mapping_prioritizes_explicit(self):
  from tools.map_all_columns import parse,enrich
  a=parse('CREATE TABLE [dbo].[Demo](\n [Cd_Ident] [int] NOT NULL\n)','db');v={'origem':'db','tabela':'Demo','coluna':'CD_IDENT','destino_proposto':'migration.id_map','regra':'candidate','status':'candidato'};self.assertEqual(enrich(a,[v])[0]['fonte_regra'],'mapa_etapa10')
