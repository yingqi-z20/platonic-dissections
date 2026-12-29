"""Finite certificate on a real parameter interval. All comparisons are integral."""
from itertools import permutations, combinations
from collections import defaultdict, Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
G=tuple(permutations(range(4)))
def turn(t,g):
    if t<3:
        pair={g[0],g[t+1]}
        if 0 not in pair:pair=set(range(4))-pair
        return max(pair)-1
    return 3+2*g[(t-3)//2]+(((t-3)&1)^parity(g))
def parity(g):return sum(g[i]>g[j] for i,j in combinations(range(4),2))%2
def read(path):
    cost=defaultdict(lambda:[0]*11)
    rows=0
    for line in Path(path).read_text().splitlines():
        h=list(map(int,line.split()));assert len(h)==19
        x=list(zip(h[:8:2],h[1:8:2]));assert all(sum(z)==0 for z in zip(*x))
        rows+=1
        for g in G:
            t=tuple(x[g.index(i)] for i in range(4))
            for j,w in enumerate(h[8:]):
                cost[t][turn(j,g)]+=w
    return rows,cost
def moves():
    for g in G:
        a=g.index(g[0]^2)-1;b=3+2*g.index(1)+parity(g)
        # displacement in units of (s,lambda)/4
        d=tuple(((-12,-4),(4,0),(4,0),(4,4))[i] for i in g)
        yield a,b,d
def test(path,ends):
    # A row of ends is (s,lambda,n_lower,n_upper), closed below and open above.
    n,w=read(path)
    assert len(ends)>=2
    for s,l,lo,hi in ends:assert 0<l<s and lo<=hi
    def forbidden(x,side):
        return any(all(hi+a*s+b*l<=4*s*side for s,l,lo,hi in ends) for a,b in x)
    def interior(x):
        return all(lo+a*s+b*l>0 for a,b in x for s,l,lo,hi in ends)
    total=0;paired=0;outside=0;force=0
    D=list(moves())
    assert len({(a,b) for a,b,d in D})==24
    for x,c in w.items():
        assert interior(x),x
        A=sum(c[:3]);B=sum(c[3:])
        fixed=forbidden(x,1)
        force+=fixed
        total+=A if fixed else max(A,B)
        for a,b,d in D:
            for side,p,h,sign in [(0,a,b,1),(1,b,a,-1)]:
                if c[p]>=0 or (fixed and side):continue
                y=tuple((i+sign*u,j+sign*v) for (i,j),(u,v) in zip(x,d))
                if forbidden(y,1-side):
                    outside+=1
                    continue
                assert y in w and c[p]+w[y][h]>=0,(x,p,y,h)
                paired+=1
    assert total<0
    print(Path(path).name,'rows',n,'formal sites',len(w),'forced A',force,'negative choices excluded',outside,'paired',paired,'total',total)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    test(Path(__file__).with_name('near.txt'),[(3,1,53,53),(2,1,36,37),(5,3,91,91)])
