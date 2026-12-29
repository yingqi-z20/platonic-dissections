"""Components of the entire graph of potential slots for one layer."""
from collections import Counter
from itertools import permutations,combinations
from math import comb
import sys
def pts(n):
    for a in range(n+1):
        for b in range(n-a+1):
            for c in range(n-a-b+1):yield a,b,c,n-a-b-c
def report(n,s=2,z=3,check=False):
    v=(-2*s-z,s,s,z)
    parent={};size={}
    def root(a):
        if a not in parent:
            parent[a]=a;size[a]=1;return a
        while parent[a]!=a:
            parent[a]=parent[parent[a]]
            a=parent[a]
        return a
    def unite(a,b):
        a=root(a);b=root(b)
        if a!=b:
            if size[a]<size[b]:a,b=b,a
            parent[b]=a
            size[a]+=size.pop(b)
    arcs=0
    for g in permutations(range(4)):
        A=g.index(g[0]^2)-1;B=3+2*g.index(1)+sum(i>j for i,j in combinations(g,2))%2
        d=[v[i] for i in g]
        for x in pts(n):
            y=tuple(a+b for a,b in zip(x,d))
            if min(y)<s:continue
            unite((x,A),(y,B));arcs+=1
    assert arcs==24*comb(n-3*s-z+3,3)
    na=sum(i<3 for x,i in parent)
    counts=Counter(size.values())
    print(n,'edges',arcs,'A',na,'B',len(parent)-na,'components',len(size),sorted(counts.items())[:12],flush=True)
    if check:
        assert na==3*comb(n+3,3) and len(size)==1
        assert all((x,b) in parent for x in pts(n) if min(x)>=s and sum(i>=z for i in x)>=2 for b in range(3,11))
    return size
if __name__=='__main__':
    if not __debug__:raise RuntimeError('use assertions')
    if len(sys.argv)>1:
        for n in map(int,sys.argv[1:]):report(n)
    else:
        assert sorted(report(39).values())==[20,82284]
        report(40,check=True)
