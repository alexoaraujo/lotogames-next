import json
import unittest
from pathlib import Path
import yaml
R=Path(__file__).resolve().parents[1]
class PeosCi(unittest.TestCase):
 def test_exact_ref_sha_budget_private_and_manual(self):
  for n,confirmation in [('ci.yml','ci-free-budget-verified'),('neon-homologacao.yml','verify-lotogames-etapa11')]:
   w=yaml.load((R/'.github/workflows'/n).read_text(),Loader=yaml.BaseLoader)
   self.assertEqual(set(w['on']),{'workflow_dispatch'})
   inputs=w['on']['workflow_dispatch']['inputs'];self.assertEqual(inputs['approved_sha']['required'],'true')
   j=next(iter(w['jobs'].values()))
   self.assertEqual(j['if'],f"inputs.confirmation == '{confirmation}' && github.repository == 'alexoaraujo/lotogames-next' && github.event.repository.private == true && github.ref == 'refs/heads/ci/etapa-14-peos' && github.sha == inputs.approved_sha")
   self.assertEqual(w['permissions'],{'contents':'read'})
 def test_sdk_is_fixed(self):
  for n in ('ci.yml','neon-homologacao.yml'):
   w=yaml.load((R/'.github/workflows'/n).read_text(),Loader=yaml.BaseLoader)
   steps=next(iter(w['jobs'].values()))['steps'];s=next(s for s in steps if s.get('uses','').startswith('actions/setup-dotnet@'))
   self.assertEqual(s['uses'],'actions/setup-dotnet@0f4a354dd5547a28c70b7853dbd95d5b67886e73');self.assertEqual(s['with']['dotnet-version'],'10.0.405')

 def test_sdk_selection_fail_closed(self):
  self.assertEqual(json.loads((R/'global.json').read_text()),{'sdk':{'version':'10.0.405','rollForward':'disable','allowPrerelease':False}})
  for n in ('ci.yml','neon-homologacao.yml'):
   w=yaml.load((R/'.github/workflows'/n).read_text(),Loader=yaml.BaseLoader)
   steps=next(iter(w['jobs'].values()))['steps']
   i=next(i for i,s in enumerate(steps) if s.get('uses','').startswith('actions/setup-dotnet@'))
   self.assertIn('test "$(dotnet --version)" = "10.0.405"',steps[i+1]['run'])
