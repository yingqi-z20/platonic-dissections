"""Classify the small cyclic quotients with every slot having degree at least two."""
from quality import graph,quality,maximum
from model import *
def split(L):
    M=maximum(L)
    if M is None:return []
    J={a:{M[r] for r in l} for a,l in L.items()}
    for v in J:
        for u in J:
            if v in J[u]:J[u]|=J[v]
    return sorted({tuple(sorted(k for k in J[u] if u in J[k])) for u in J},key=len)
def summands(L,M,part):
    avail={u:[r for r in L[u] if M[r] in part] for u in part}
    v=(-7,2,2,3)
    step={(A[g],B[g]):tuple(v[i] for i in G[g][:3]) for g in range(24)}
    assert len(step)==24
    result=set();n=0
    def dfs(k,done,delta):
        nonlocal n
        if k==len(part):
            result.add(delta);n+=1;return
        a=part[k]
        for r in avail[a]:
            if r in done:continue
            dfs(k+1,done|{r},add(delta,step[a[1],r[1]]))
    dfs(0,set(),(0,0,0))
    return result,n
def zero(L):
    M=maximum(L)
    c={(0,0,0)};count=1
    for part in split(L):
        vals,n=summands(L,M,part)
        count*=n
        c={(a+x,b+y,d+z) for a,b,d in c for x,y,z in vals}
    return (0,0,0) in c,count,len(c)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions on')
    for p in (11,22,33):
        kinds=Counter()
        for l in Path(f'tmp/layers/full{p}').read_text().splitlines():
            s,z,t,a,b,f,m,da,db=map(int,l.split())
            L,R=graph(l)
            assert p==t and s==2 and z==3
            assert min(map(len,L.values()))>=2 and min(map(len,R.values()))>=2
            base=not any((f>>i^f>>(i%11))&1 for i in range(p))
            if maximum(L) is None:
                kinds['Hall']+=1;continue
            if base:
                hit,n,h=zero(L)
                print(p,a,b,n,h,hit,flush=True)
                kinds['repeat balanced' if hit else 'repeat unbalanced']+=1
            else:
                T=Pattern(str(a)+str(b));T.test()
                assert T.w==(0,1,a,b) and T.p==p and T.C=={i for i in range(t) if f>>i&1}
                kinds['new balanced']+=1
        print('total',p,sorted(kinds.items()),flush=True)
