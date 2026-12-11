import hashlib, json, unittest
from pathlib import Path
from tools.verify_neon_schema import verify, BASE
R=Path(__file__).resolve().parents[1]
class Etapa12(unittest.TestCase):
    def test_expected_schema(self):
        self.assertEqual(verify(BASE.read_text().splitlines()),32)
    def test_missing_object(self):
        with self.assertRaises(ValueError): verify(BASE.read_text().splitlines()[1:])
    def test_drift_column(self):
        with self.assertRaises(ValueError): verify(BASE.read_text().replace('id,player_id,code,unit','id,code,unit').splitlines())
    def test_migrations_preserved(self):
        r=json.loads((R/'legacy-evidence/neon_etapa11_resultado.json').read_text())
        self.assertEqual(len(r['migrations']),5)
        for m in r['migrations']:
            self.assertEqual(hashlib.sha256((R/'db/migrations'/m['file']).read_bytes()).hexdigest(),m['source_sha256'])
    def test_existing_no_install(self):
        s=(R/'tools/neon_verify_existing.sh').read_text()
        self.assertIn('verify-full',s); self.assertIn('ep-morning-feather-b6tdnerz',s)
        self.assertNotIn('db/migrations/',s);self.assertIn('etapa12_persistence_assertions.sql',s)
    def test_workflow_separation(self):
        s=(R/'.github/workflows/neon-homologacao.yml').read_text(); c=(R/'.github/workflows/ci.yml').read_text()
        self.assertIn('neon_verify_existing.sh',s);self.assertNotIn('neon_homologacao.sh',s)
        self.assertIn('neon_readonly_http.py',s);self.assertIn('discover -s tests/integration',c)
    def test_host_tls_guard(self):
        s=(R/'src/LotoGames.Api/Program.cs').read_text()
        self.assertIn('LOTO_LAB_DB_EXPECTED_HOST',s);self.assertIn('SslMode.VerifyFull',s)
    def test_rollback_assertions(self):
        s=(R/'db/tests/etapa12_persistence_assertions.sql').read_text()
        self.assertIn("ERRCODE='PZ012'",s);self.assertIn("WHEN SQLSTATE 'PZ012'",s)
    def test_smoke_subset(self):
        from tools.neon_readonly_http import CASES
        self.assertEqual(sum(len(names) for _,names in CASES),9)
        self.assertFalse(any(any(x in n for x in ('register','concurrent','revision','draft','review_flow')) for _,names in CASES for n in names))
