"""Run only non-mutating database HTTP scenarios on the installed Neon baseline.
Authentication calls create in-memory tokens only. Full mutation/concurrency tests
belong on the disposable PostgreSQL service in ci.yml.
"""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tests/integration'))
from test_http import HttpIntegration
from test_etapa10_http import ModernLab
from test_etapa11_http import GovernanceLab
CASES = (
    (HttpIntegration, ('test_01_health','test_02_catalog','test_03_history')),
    (ModernLab, ('test_16_schedule','test_17_session_detail','test_18_statement','test_19_reconciliation')),
    (GovernanceLab, ('test_23_summary_authorized','test_24_resource_list')),
)
if __name__ == '__main__':
    suite = unittest.TestSuite(cls(name) for cls,names in CASES for name in names)
    sys.exit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
