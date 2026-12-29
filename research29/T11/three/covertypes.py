from itertools import permutations,combinations
from collections import Counter
from functools import lru_cache
G=list(permutations(range(4)))
def compose(a,b):return tuple(a[i] for i in b)
@lru_cache(None)
def blocks(H):
    w=[g for k,g in enumerate(G) if H>>k&1]
    return frozenset(sum(1<<G.index(compose(h,p)) for h in w) for p in G)
def iscyclic(g):return any(G[j]!=compose(p,p) and compose(p,p)!=G[0] for j,p in enumerate(G) if g>>j&1)
@lru_cache(None)
def feas(A,B,C):
    full=(1<<24)-1
    ans=set()
    for w in combinations(C,4):
        t=full^sum(w)
        for k in range(4):
            for h in combinations(A,k):
                f=t^sum(h)
                if f&t==f and sum(x for x in B if x&f==x)==f:ans.add(k)
    return tuple(sorted(ans))
if __name__=='__main__':
    d=Counter();s=Counter()
    for line in open('tmp/norm.list'):
        a,b,c,j,v,*n=map(int,line.split())
        if j:a,b=b,a
        L,H,Q=map(blocks,[a,b,c])
        F=feas(L,H,Q)
        A=next(t for t in L if t&1);B=next(t for t in H if t&1)
        d[iscyclic(A),iscyclic(B),A==B,F]+=1
    print(d)
