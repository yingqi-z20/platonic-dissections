"""Integer bounding box and complementary fractional layers in T_(h/2)."""
from collections import Counter
from itertools import combinations,permutations,product
from math import comb
from fractions import Fraction as Q
from functools import lru_cache
import sys
D=lambda N:comb(N+3,3) if N>=0 else 0
def layer(h,r):
    p=(11+r)//2
    return [(N,h-4-N,Q((D(N)+D(h-4-N))*r+(D(N)-D(h-4-N))*11,22*r)) for N in range((h-1)//2, (h-8)//2, -1) if 0<h-2*N<8 and N>=0]
def legal(h,r):
    return all(x>=0 and (x*24).denominator==1 for i,j,x in layer(h,r))
def B(n,w):
    a,b,c,d=w
    return D(n)-sum(D(n-v) for v in w)+sum(D(n-x-y) for x,y in combinations(w,2))-sum(D(n-sum(w)+v) for v in w)+D(n-sum(w))
def sortedpts(n):
    for d in range(n//4+1):
        for c in range(d,(n-d)//3+1):
            for b in range(c,(n-d-c)//2+1):
                x=n-b-c-d,b,c,d
                yield x,len(set(permutations(x)))
@lru_cache(None)
def pts(n):return tuple(sortedpts(n))
def dist(x,w):
    return sum(max(a+1-b,0) for a,b in zip(x,w))
def boxes(h,r,ct=None):
    p=(11+r)//2;m=11-p
    H=h//2
    L=layer(h,r)
    if not legal(h,r):return
    maxX=max(x for n,y,x in L)
    for d in range(1,H//3+1):
        for c in range(d,(H-d)//2+1):
            for b in range(c,H-c-d+1):
                if b*c*d<maxX:continue
                for a in range(b,h-b-c-d+1):
                    w=(a,b,c,d)
                    for u in range(h-sum(w)+1):
                        v=h-sum(w)-u
                        if max(u,v)>H:continue
                        # width in first coord at least one vertex's height
                        if 2*a<h-2*max(u,v):continue
                        if ct is not None:ct[0]+=1
                        if any(x>B(N-u,w) for N,M,x in L):continue
                        if ct is not None:ct[1]+=1
                        ok=True
                        for N,M,x in L:
                            hist=Counter()
                            for t,k in pts(N):hist[dist(t,w)]+=k
                            if max(hist)>max(u,v) or sum(k for i,k in hist.items() if i>v)>p*x or sum(k for i,k in hist.items() if i>u)>D(N)-p*x:
                                ok=False;break
                        if not ok:continue
                        if ct is not None:ct[2]+=1
                        yield u,v,w
if __name__=='__main__':
    for h in map(int,sys.argv[1:]):
        for r in range(1,10,2):
            if not legal(h,r):continue
            ct=Counter();t=list(boxes(h,r,ct))
            print(h,r,layer(h,r),ct,len(t),t[:5],flush=True)
