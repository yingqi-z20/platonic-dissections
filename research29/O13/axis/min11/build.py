"""Materialize the odd-prime test with the angle-independent diagonal cancellations."""
from pathlib import Path
D=Path(__file__).resolve().parent

def generate(tmp):
    base=D.parent/'odd'
    for n in ('prime','couple'):
        s=(base/(n+'.cpp')).read_text()
        expr='r[i] * (a[j] * a[l] + b[j] * b[l])'
        assert s.count(expr)==1
        s=s.replace(expr,'terms(i, j, l)')
        if n=='prime':
            cut=s.index('int quality(')
            s=s[:cut]+(D/'terms.inc').read_text()+'\n'+s[cut:]
        (tmp/(n+'.cpp')).write_text(s)
