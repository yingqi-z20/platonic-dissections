"""Balanced one-period choices and diagnostics for a more flexible interior."""
from itertools import permutations,combinations
from collections import Counter
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from period import G,A,B,phase,metrics

def balanced(v,x,C,once=True):
    D=phase(x,v)
    options={}
    for j,d in enumerate(D):
        for c in C:
            a=(c-d)%11
            if a not in C:options[a,j]=(a*3+A[j],33+8*c+B[j])+((121+j,) if once else ())
    rows={}
    for e,q in options.items():
        for k in q:rows.setdefault(k,set()).add(e)
    need=72 if once else 48
    if len(rows)<need:return
    def walk(covered,out):
        if len(covered)==need:
            if not once and any(sum(v[G[j][i]] for _,j in out) for i in range(4)):return
            yield sorted(out);return
        n=99
        for i,r in rows.items():
            if i in covered:continue
            z=[j for j in r if covered.isdisjoint(options[j])]
            if len(z)<n:choices=z;n=len(z)
            if n==0:return
        for e in choices:yield from walk(covered|set(options[e]),out+[e])
    yield from walk(set(),[])
def aslist(t):
    return '/'.join(str(a)+''.join(chr(65+j) for b,j in t if a==b) for a in sorted(set(a for a,j in t)))
if __name__=='__main__':
    s,z,x,C=3,4,(0,1,2,3),(0,2,4);v=(-2*s-z,s,s,z)
    a=list(balanced(v,x,C,False));print(len(a))
    for t in a[:5]:print(aslist(t))
