import hashlib,json,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class PublicFreeLockfiles(unittest.TestCase):
 def test_runner_lockfiles_exact(self):
  for path,sha in (
   ('src/LotoGames.Api/packages.lock.json','cb1284433909abd418de52286099bb281965169671e116fee7cf67a2f47e12e9'),
   ('apps/web/package-lock.json','06efe6ef00d945efb1900fa845f7465dc97fce7af56d11fc0ac0f317a26df38b')):
   data=(R/path).read_bytes()
   self.assertEqual(hashlib.sha256(data).hexdigest(),sha)
   self.assertTrue(json.loads(data))
