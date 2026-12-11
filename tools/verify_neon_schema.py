"""Verify exact table/view names and column order against the observed Neon baseline.
This checks structural names/order, not complete type/default/constraint equivalence.
"""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[1] / 'legacy-evidence/neon_etapa12_columns.txt'
def verify(lines):
    expected = BASE.read_text().splitlines()
    actual = [line.strip() for line in lines if line.strip()]
    if sorted(actual) != sorted(expected):
        raise ValueError('Neon schema drift: object names or column order differ')
    return len(expected)
if __name__ == '__main__':
    print(f'Schema matches observed baseline: {verify(sys.stdin)} objects')
