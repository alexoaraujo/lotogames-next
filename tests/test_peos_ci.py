import json
import xml.etree.ElementTree as ET
import unittest
from pathlib import Path
import yaml
R=Path(__file__).resolve().parents[1]
class PeosCi(unittest.TestCase):
 def test_exact_ref_sha_budget_public_and_manual(self):
  for n,confirmation in [('ci.yml','ci-free-budget-verified'),('neon-homologacao.yml','verify-lotogames-etapa11')]:
   w=yaml.load((R/'.github/workflows'/n).read_text(),Loader=yaml.BaseLoader)
   self.assertEqual(set(w['on']),{'workflow_dispatch','pull_request','push'} if n == 'ci.yml' else {'workflow_dispatch'})
   inputs=w['on']['workflow_dispatch']['inputs'];self.assertEqual(inputs['approved_sha']['required'],'true')
   j=w['jobs']['verify' if n == 'ci.yml' else 'verify_neon']
   ref_guard = "(github.ref == 'refs/heads/fix/peos-locked-build' || github.ref == 'refs/heads/development' || github.ref == 'refs/heads/preview' || github.ref == 'refs/heads/main')" if n == 'ci.yml' else "github.ref == 'refs/heads/preview' && vars.LOTO_NEON_HOMOLOGATION_ENABLED == 'true'"
   expected=f"inputs.confirmation == '{confirmation}' && github.repository == 'alexoaraujo/lotogames-next' && github.event.repository.private == false && {ref_guard} && github.sha == inputs.approved_sha"
   if n == 'ci.yml':
    self.assertNotIn('if',j)
    gate=j['steps'][0]
    self.assertEqual(gate['name'],'Validate public CI admission')
    manual=expected.replace("github.repository == 'alexoaraujo/lotogames-next' && github.event.repository.private == false && ","")
    common="github.repository == 'alexoaraujo/lotogames-next' && github.event.repository.private == false"
    expected=common+" && ((github.event_name == 'workflow_dispatch' && "+manual+") || (github.event_name == 'pull_request' && (github.base_ref == 'development' || github.base_ref == 'preview' || github.base_ref == 'main')) || (github.event_name == 'push' && github.ref == 'refs/heads/development'))"
    self.assertEqual(gate['env']['ADMISSION_ALLOWED'],'${{ '+expected+' }}')
    self.assertEqual(gate['run'],'test "$ADMISSION_ALLOWED" = true')
   else:
    self.assertNotIn('if',j)
    self.assertEqual(j['needs'],'admission')
    admission=w['jobs']['admission']
    self.assertNotIn('environment',admission)
    self.assertEqual(admission['steps'][0]['env']['ADMISSION_ALLOWED'],'${{ '+expected+' }}')
    self.assertEqual(admission['steps'][0]['run'],'test "$ADMISSION_ALLOWED" = true')
    self.assertNotIn('secrets.',str(admission))
   self.assertEqual(w['permissions'],{'contents':'read'})
 def test_sdk_is_fixed(self):
  for n in ('ci.yml','neon-homologacao.yml'):
   w=yaml.load((R/'.github/workflows'/n).read_text(),Loader=yaml.BaseLoader)
   steps=w['jobs']['verify' if n == 'ci.yml' else 'verify_neon']['steps'];s=next(s for s in steps if s.get('uses','').startswith('actions/setup-dotnet@'))
   self.assertEqual(s['uses'],'actions/setup-dotnet@0f4a354dd5547a28c70b7853dbd95d5b67886e73');self.assertEqual(s['with']['dotnet-version'],'10.0.405')

 def test_sdk_selection_fail_closed(self):
  self.assertEqual(json.loads((R/'global.json').read_text()),{'sdk':{'version':'10.0.405','rollForward':'disable','allowPrerelease':False}})
  for n in ('ci.yml','neon-homologacao.yml'):
   w=yaml.load((R/'.github/workflows'/n).read_text(),Loader=yaml.BaseLoader)
   steps=w['jobs']['verify' if n == 'ci.yml' else 'verify_neon']['steps']
   i=next(i for i,s in enumerate(steps) if s.get('uses','').startswith('actions/setup-dotnet@'))
   self.assertIn('test "$(dotnet --version)" = "10.0.405"',steps[i+1]['run'])

 def test_security_audit_fail_closed(self):
  project=ET.parse(R/'src/LotoGames.Api/LotoGames.Api.csproj').getroot()
  self.assertEqual(project.findtext('PropertyGroup/NuGetAudit'),'true')
  self.assertEqual(project.findtext('PropertyGroup/NuGetAuditMode'),'all')
  self.assertTrue({'NU1900','NU1903','NU1904','NU1905'} <= set(project.findtext('PropertyGroup/WarningsAsErrors').split(';')))
  self.assertEqual(next(p.attrib['Version'] for p in project.findall('.//PackageReference') if p.attrib['Include']=='Microsoft.Bcl.Cryptography'),'10.0.16')
  ci=yaml.load((R/'.github/workflows/ci.yml').read_text(),Loader=yaml.BaseLoader)
  job=ci['jobs']['verify']
  self.assertNotIn('environment',job)
  self.assertNotIn('secrets.',(R/'.github/workflows/ci.yml').read_text())
  step=next(s for s in job['steps'] if s.get('name')=='Use committed npm lockfile')
  self.assertIn('npm audit --audit-level=high',step['run'])
  self.assertLess(step['run'].index('npm audit --audit-level=high'),step['run'].index('npm run build'))

 def test_ci_requires_committed_lockfiles(self):
  w=yaml.load((R/'.github/workflows/ci.yml').read_text(),Loader=yaml.BaseLoader)
  steps=w['jobs']['verify']['steps']
  restore=next(s for s in steps if s.get('name')=='Restore NuGet dependencies')['run']
  npm=next(s for s in steps if s.get('name')=='Use committed npm lockfile')['run']
  self.assertIn('test -s src/LotoGames.Api/packages.lock.json',restore)
  self.assertIn('--locked-mode',restore)
  self.assertNotIn('--use-lock-file',restore)
  self.assertIn('test -s package-lock.json',npm)
  self.assertNotIn('npm install',npm)
