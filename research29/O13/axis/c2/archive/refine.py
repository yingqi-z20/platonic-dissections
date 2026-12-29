from pathlib import Path
from functools import cache
from itertools import product
from math import gcd,prod
from collections import Counter,defaultdict
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'c1'))
from roots import Lattice,add,equations

def records(f):
 for line in f:
    j,m,*v=map(int,line.split())
    assert j==1 and sum(v[:13])==m and sum(v[13:])==13-m and v[0]>=1 and v[13]>=1
    assert all(sum(v[i]*v[(i+j)%13]-v[i+13]*v[13+(i+j)%13]for i in range(13))==2*m-13 for j in range(13))
    yield m, tuple((i,x-(i==0),y-(i==0))for i,(x,y)in enumerate(zip(v[:13],v[13:]))if x+y>2*(i==0))
@cache
def split(x,p,q,lo=(0,1)):
 if p+q==0:return ((),)
 return tuple(((x,a,b),)+r for a in range(p+1)for b in range(q+1)if (a,b)>=lo for r in split(x,p-a,q-b,(a,b)))
def tables(f):
 for m,L in records(f):
    for U in product(*(split(*z)for z in L)):
       W=sum(U,())
       if min(p+q for x,p,q in W)>1 or max(p+q for x,p,q in W)<2:continue
       if not any(p==q for x,p,q in W):
          if not any((a-b)*(p-q)>0 and (p-q)%(a-b)==0 for i,(_,p,q) in enumerate(W)for k,(_,a,b)in enumerate(W)if i!=k and a+b>=2):continue
       yield m, W+((0,1,1),)

def cycle(W):
 n=len(W)-1
 A=[tuple(int(i==j)for i in range(n))for j in range(n+1)]
 return equations((None,None,W),A)
def rank(W,M):
 n=len(W)-1
 H=Lattice(n)
 E=[P.copy()for P in M[1:]]
 for P in E:
    for u,c in M[0].items():
        P[u]-=c
        P[tuple(-x for x in u)]-=c
    P[(0,)*n]-=sum(P.values())
 change=True
 while change:
    change=False
    for P in E:
        f=Counter()
        for k,c in P.items():
            f[H.reduce(k)]+=c
        f={k:c for k,c in f.items()if c}
        if not f:continue
        assert sum(f.values())==0
        if max(map(abs,f.values()))*2==sum(map(abs,f.values())):
            v=next(iter(f))
            for u in f:change|=H.put(add(u,v,1,-1))
 return H,E

if __name__=='__main__':
 S=Counter();R=Counter();A=Counter();Z=Counter();B=Counter()
 for m,W in tables(open('bins.out')):
    n=len(W)-1
    M=cycle(W)
    S[m,n]+=1
    C=M[0];w=tuple(sorted(C.values()))
    A[m,w]+=1
    H,E=rank(W,M)
    Z[len(H.U)-n,H.size()]+=1
    if H.size()!=1:R[m,w,len(H.U)-n,H.size()]+=1
    if min(map(len,M[1:]))>1 and sum(4*c for c in w if c>0)>=2*m-13:B[m,w]+=1
 print(sum(S.values()),S);print(A);print(sum(R.values()),Z);print(R.most_common(32));print(B)
