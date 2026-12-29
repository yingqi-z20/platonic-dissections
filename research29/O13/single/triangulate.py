"""Subdivide only the surviving positive cones; all arithmetic is exact."""
from fractions import Fraction
from itertools import combinations
from math import lcm
from generate import normray
from counts import rank
from fan import fan
from sample import save,records
import sys


def dependence(R):
    # Each row is (combination of old rays, coefficients of this combination).
    k=len(R)
    rows={}
    for j,v in enumerate(R):
        r=list(map(Fraction,v))+[Fraction(j==t) for t in range(k)]
        for i in sorted(rows):
            if r[i]:
                r=[a-r[i]*b for a,b in zip(r,rows[i])]
        e=next((i for i,x in enumerate(r[:9])if x),-1)
        if e<0:
            a=r[9:]
            z=lcm(*(x.denominator for x in a))
            w=tuple(int(x*z)for x in a)
            assert min(w)<0<max(w)
            for h in range(9):assert sum(c*v[h]for c,v in zip(w,R))==0
            if sum(x>0 for x in w)>sum(x<0 for x in w):
                w=tuple(-x for x in w)
            return w
        rows[e]=[x/r[e]for x in r]
    return None


def simple(R):
    a=dependence(R)
    if a is None:
        assert len(R)==rank(R)
        yield R
        return
    pos=[j for j,x in enumerate(a) if x>0]
    # Replace x>0 by x-t*a, t=min_{a_i>0}(x_i/a_i).
    for k in range(1,len(pos)+1):
        for B in combinations(pos,k):
            yield from simple([r for j,r in enumerate(R)if j not in B])


def star(R,levels=1):
    # Recursive partial weak order of the positive coefficients.
    if not levels or len(R)<2:
        yield R
        return
    m=normray(tuple(map(sum,zip(*R))))
    for mask in range((1<<len(R))-1):
        V=[v for j,v in enumerate(R)if mask>>j&1]
        for T in star(V,levels-1):
            yield [m]+T


def cover(L,d):
    for i,R,S in L:
        for V in simple(R):
            for Y in star(V,d):
                yield i,Y,S


def read(stage,k):
    return [(i,R,S)for j in range(4)for i,R,S in records(open(f'{stage}{j}.out'))if rank(R)==k]


def write(L,name,n):
    loads=[0]*n
    out=[open(f'{name}{j}.in','w')for j in range(n)]
    for i,R,S in L:
        j=loads.index(min(loads))
        save(i,R,S,out[j])
        loads[j]+=len(S)+1
    for f in out:f.close()
    return loads

if __name__=='__main__':
    from collections import Counter
    stage,k,d,out,n=sys.argv[1:]
    L=read(stage,int(k))
    print('regions',len(L),'pairs',sum(len(S)for i,R,S in L))
    M=list(cover(L,int(d)))
    print('subregions',len(M),'pairs',sum(len(S)for i,R,S in M),Counter(len(R)for i,R,S in M))
    print('weights',write(M,out,int(n)))
