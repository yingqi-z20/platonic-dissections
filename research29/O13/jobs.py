"""Refine a relative open parameter cone by comparing two coefficients."""
from geometry import *
from math import gcd
def parse(stream):
    for s in stream:
        name,a,n,m=s.split()
        tables=[tuple(map(int,next(stream).split())) for _ in range(int(n))]
        for j in range(int(m)):
            k,*V=map(int,next(stream).split())
            assert k*9==len(V)
            yield name,int(a),tables,[tuple(V[9*i:9*i+9]) for i in range(k)]

def shrink(v):
    return tuple(x//gcd(*v) for x in v)
def printone(name,ac,tables,t):
    print(name,ac,len(tables),1)
    for u in tables:print(*u)
    print(len(t),*(x for v in t for x in shrink(v)))
def branch(r,i,j):
    s=tuple(x+y for x,y in zip(r[i],r[j]))
    v=[q for k,q in enumerate(r) if k!=i and k!=j]
    return [v+[s],v+[s,r[i]],v+[s,r[j]]]
def split(args):
    for name,a,w,r in parse(sys.stdin):
        if args and not any(name.startswith(s) for s in args):continue
        if len(r)<2:
            printone(name,a,w,r)
            continue
        i,j=(1,2) if name.startswith('adj') and len(r)==3 else ((1,3) if len(r)==4 and name.startswith('opp') else (0,1))
        for k,v in enumerate(branch(r,i,j)):
            printone(name+'.'+str(k),a,w,v)
if __name__=='__main__': split(sys.argv[1:])
