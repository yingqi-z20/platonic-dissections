"""Verify the open cover of the translation parameter and each cell contradiction."""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import subprocess
if not __debug__:
    raise SystemExit('run without -O')
base=Path(__file__).resolve().parent
p=base/'work/pure-ubsan'
p.parent.mkdir(exist_ok=True)
subprocess.run(['c++','-Wall','-Wextra','-O3','-std=c++17','-fsanitize=undefined',
                '-fno-sanitize-recover=all',str(base/'pure.cpp'),'-o',str(p)],check=True)
eps=F(1,500)
intervals=[]
total=0
for m in range(4,27,2):
    r=F(1,6*m)-F(7,3)*eps
    assert r>0
    for k in range(m//2+1):
        t=F(k,m)
        intervals.append((t-r,t+r))
    t=subprocess.check_output([str(p),str(m)],text=True).strip()
    assert t==f'M={m} rows={4*comb(2*m+1,3)} charts={144*(m//2+1)} depth=3'
    print(t,flush=True)
    total+=144*(m//2+1)
intervals.sort()
a,b=intervals[0]
assert a<0
for l,h in intervals[1:]:
    assert b>l
    b=max(b,h)
assert b>F(1,2)
print('open intervals',len(intervals),'configurations',total,'margin',eps,'PASS')
