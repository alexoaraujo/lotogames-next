"""Offline migration profiling; never writes to a database."""
from decimal import Decimal, InvalidOperation
from collections import Counter, defaultdict
import hashlib, json, uuid
NAMESPACE=uuid.UUID('81427d09-5878-4131-8eb6-aef9660302a8')

def mapped_id(source, table, old_id):
    if not all(isinstance(v,str) and v.strip() for v in (source,table,old_id)): raise ValueError('empty source identifier')
    return str(uuid.uuid5(NAMESPACE,json.dumps([source,table,old_id],ensure_ascii=False,separators=(',',':'))))

def profile(rows,key):
    counts=Counter(str(r[key]) for r in rows if r.get(key) is not None)
    return {'rows':len(rows),'null_keys':sum(r.get(key) is None for r in rows),'duplicate_keys':sorted(k for k,v in counts.items() if v>1)}

def check_journal(entries):
    if len(entries)<2: return False
    units={e['unit'] for e in entries}
    if len(units)!=1 or not units <= {'BRL','CREDIT','PROMO_CREDIT'}: return False
    try: values=[Decimal(str(e['amount'])) for e in entries]
    except (InvalidOperation,ValueError): return False
    if any(not x.is_finite() or x==0 for x in values): return False
    if units!={'BRL'} and any(x!=x.to_integral_value() for x in values): return False
    try:
        if any(abs(x)>=Decimal('10000000000000000') or x!=x.quantize(Decimal('0.0001')) for x in values): return False
    except InvalidOperation: return False
    return sum(values,Decimal(0))==0

def fingerprint(row):
    return hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
