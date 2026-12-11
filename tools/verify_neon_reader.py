"""Compare read-only catalog visibility to the observed Etapa 12 baseline."""
from pathlib import Path
import sys
BASE = Path(__file__).resolve().parents[1] / 'legacy-evidence/neon_etapa12_columns.txt'
ALLOWED = {'identity','catalog','games','accounting','audit','migration'}
def verify(lines):
    expected = [x for x in BASE.read_text().splitlines() if x.split('.',1)[0] in ALLOWED]
    actual = [x.strip() for x in lines if x.strip()]
    if sorted(actual) != sorted(expected):
        raise ValueError('Unexpected reader visibility or column drift')
    return len(expected)
if __name__ == '__main__':
    print(f'Reader schema matches: {verify(sys.stdin)} objects')
