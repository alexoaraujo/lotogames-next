import json,subprocess,unittest
from pathlib import Path
import yaml
R=Path(__file__).resolve().parents[1]
class Etapa14(unittest.TestCase):
 def workflow(self,name):return yaml.load((R/'.github/workflows'/name).read_text(),Loader=yaml.BaseLoader)
 def test_workflow_event_separation(self):
  self.assertEqual(set(self.workflow('ci.yml')['on']),{'workflow_dispatch','pull_request','push'})
  self.assertEqual(set(self.workflow('neon-homologacao.yml')['on']),{'workflow_dispatch'})
  self.assertEqual(self.workflow('ci.yml')['on']['pull_request']['branches'],['development','preview','main'])
  self.assertEqual(self.workflow('ci.yml')['on']['push']['branches'],['development'])
 def test_disposable_confirmation_and_target(self):
  w=self.workflow('ci.yml');j=w['jobs']['verify'];guard=j['steps'][0]['env']['ADMISSION_ALLOWED'];self.assertIn('ci-free-budget-verified',guard);self.assertIn('alexoaraujo/lotogames-next',guard);self.assertIn('refs/heads/development',guard)
 def test_neon_confirmation_and_target(self):
  j=self.workflow('neon-homologacao.yml')['jobs']['admission']['steps'][0]['env']['ADMISSION_ALLOWED'];self.assertIn('verify-lotogames-etapa11',j);self.assertIn('refs/heads/preview',j)
 def test_lockfile_validation_workflows(self):
  for n in ('ci.yml','neon-homologacao.yml'):
   w=(R/'.github/workflows'/n).read_text();self.assertIn('--locked-mode',w);self.assertIn('npm ci --no-audit --no-fund',w)
   self.assertNotIn('--use-lock-file',w);self.assertNotIn('npm install --package-lock-only',w)
   self.assertIn('test -s src/LotoGames.Api/packages.lock.json',w);self.assertIn('test -s package-lock.json',w)
 def test_low_storage_artifacts(self):
  for n in ('ci.yml','neon-homologacao.yml'):
   w=self.workflow(n);j=w['jobs']['verify' if n == 'ci.yml' else 'verify_neon'];upload=next(s for s in j['steps'] if s.get('uses','').startswith('actions/upload-artifact'))
   self.assertEqual(upload['if'],'always()');self.assertEqual(set(upload['with']['path'].split()),{'src/LotoGames.Api/packages.lock.json','apps/web/package-lock.json'})
 def test_oidc_only_disposable(self):
  w=(R/'.github/workflows/ci.yml').read_text();self.assertIn('python tools/oidc_disposable.py --run-api',w);self.assertNotIn('oidc_disposable.py',(R/'.github/workflows/neon-homologacao.yml').read_text())
 def test_publish_guard(self):
  s=(R/'tools/publish_private_etapa14.sh').read_text();self.assertIn('actions/permissions',s);self.assertIn('== false',s);self.assertIn('git push --atomic',s);self.assertNotIn('--force',s);self.assertIn('Divergent remote ref',s);self.assertIn('remote_refs=$(git ls-remote',s)
 def test_secret_scope(self):
  s=(R/'tools/configure_neon_reader_secrets.sh').read_text();self.assertIn('Username=loto_lab_reader',s);self.assertIn('SSL Mode=VerifyFull',s);self.assertIn('read -rs',s);self.assertNotIn('loto_audit_owner',s);self.assertEqual(s.count('| gh secret set '),2)
 def test_shell_syntax(self):
  for n in ('publish_private_etapa14.sh','configure_neon_reader_secrets.sh','neon_verify_reader.sh'):
   self.assertEqual(subprocess.run(['bash','-n',str(R/'tools'/n)],capture_output=True).returncode,0)
 def test_fixture_scope_fail_closed(self):
  s=(R/'src/LotoGames.Api/Program.cs').read_text();self.assertEqual(s.count('Subject(user)=="admin" ? Results.Json(await s.Read('),2)
 def test_libpq_ca(self):
  s=(R/'tools/neon_verify_reader.sh').read_text();self.assertIn('PGSSLROOTCERT=/etc/ssl/certs/ca-certificates.crt',s);self.assertIn('PGSSLMODE=verify-full',s)

 def test_public_workflows_are_separated(self):
  ci=self.workflow('ci.yml')['jobs']['verify'];self.assertNotIn('environment',ci)
  self.assertIn("github.event.repository.private == false",ci['steps'][0]['env']['ADMISSION_ALLOWED'])
  self.assertNotIn('if',ci)
  self.assertIn("github.event.repository.private == false",self.workflow('neon-homologacao.yml')['jobs']['admission']['steps'][0]['env']['ADMISSION_ALLOWED'])
  self.assertNotIn('secrets.',(R/'.github/workflows/ci.yml').read_text())
  neon=self.workflow('neon-homologacao.yml')['jobs']['verify_neon'];self.assertEqual(neon['environment'],'Neon-Homologacao')
  self.assertIn("vars.LOTO_NEON_HOMOLOGATION_ENABLED == 'true'",self.workflow('neon-homologacao.yml')['jobs']['admission']['steps'][0]['env']['ADMISSION_ALLOWED'])
