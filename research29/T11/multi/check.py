"""Directly count images under the actual 11 permutations, without flow or type tables."""
from pathlib import Path
from itertools import permutations
from collections import Counter,deque
from math import comb
import sys
G=list(permutations(range(4)))
def prod(g,h):return tuple(g[i] for i in h)
def power(p):return prod(p,p)
a=(2,1,3,0)
B=[G[0],a,power(a)]
A=[p for p in G if {p[0],p[2]} in ({0,2},{1,3})]
assert len(A)==8 and len(set(B))==3
F=[([G.index(prod(p,g)) for p in A],[G.index(prod(p,g)) for p in B]) for g in G]
V=(-7,2,2,3)
def pointlist(n):
    return [(a,b,c,n-a-b-c) for a in range(n+1) for b in range(n-a+1) for c in range(n-a-b+1)]
def examine(neigh):
    assert all(len(row)==11 for row in neigh)
    seen={};parent={};size=[];witness=None
    for v in range(len(neigh)):
        if v in seen:continue
        parent[v]=None;seen[v]=0;q=[v]
        for u in q:
            for b in neigh[u]:
                assert u!=b
                if b not in seen:seen[b]=1-seen[u];parent[b]=u;q.append(b)
                elif seen[u]==seen[b] and witness is None:
                    def up(x):
                        C=[]
                        while x is not None:C.append(x);x=parent[x]
                        return C
                    l=up(u);r=up(b)
                    while l[-1]==r[-1]:j=l.pop();r.pop()
                    t=l+[j]+r[::-1];assert len(t)%2 and len(set(t))==len(t)
                    assert all(t[i-1] in neigh[t[i]] for i in range(len(t)))
                    witness=t
        size.append(len(q))
    print('components',len(size),'largest',max(size),'odd cycle',witness)
    return witness
def check(file,exposures=False):
    with open(file) as f:
        n,m,c=map(int,next(f).split())
        U=f.read().split()
    X=pointlist(n);d={x:i for i,x in enumerate(X)}
    assert len(U)==len(X) and 1<=c<=m
    cnt=bytearray(24*len(X))
    total=0;hist=Counter();types=Counter();images=[]
    graph=(m==2 and c==1);at=[-1]*len(cnt) if graph else None
    adj=[];no=0
    for x,i in d.items():
        row=U[i];assert len(row)==24
        for g,ch in enumerate(row):
            if ch=='.':continue
            w=int(ch);assert 1<=w<=c
            hist[w]+=1;total+=w
            y=tuple(x[j]+V[G[g][j]] for j in range(4))
            assert y in d
            if graph:adj.append([])
            for start,targets in zip((24*i,24*d[y]),F[g]):
                for target in targets:
                    q=start+target;cnt[q]+=w
                    if graph:
                        v=at[q]
                        if v<0:at[q]=no
                        else:adj[v].append(no);adj[no].append(v)
            no+=1
    assert total*11==m*len(cnt)
    assert min(cnt)==max(cnt)==m
    print('layer',n,'cover',m,'bound',c,'targets',len(cnt),'source weight',total,'multiplicity',sorted(hist.items()),flush=True)
    if graph and exposures:assert examine(adj) is not None
    return n,m,c
if __name__=='__main__':
    if not __debug__:raise RuntimeError('use assertions')
    if len(sys.argv)>1:
        for file in sys.argv[1:]:check(file,True)
    else:
        folder=Path(__file__).resolve().parent/'cert'
        for n in (41,42,43):
            w=[]
            for m,c in [(2,1),(3,2)]:
                f=folder/('%d_%d.dat'%(m,n))
                assert check(f,True)==(n,m,c)
                w.append([0 if u=='.' else int(u) for u in ''.join(f.read_text().split()[3:])])
            cnt=Counter(v-u for u,v in zip(*w))
            assert set(cnt)=={-1,0,1}
            print('difference',n,sorted(cnt.items()))
