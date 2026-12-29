"""Recompute degrees, quotient matching and alternating components."""
from interior import *
from period import maximum

def graph(line):
    s,z,p,a,b,f,m,da,db=map(int,line.split())
    x=(0,1,a,b)
    v=(-2*s-z,s,s,z)
    C={i for i in range(p) if (f>>i)&1}
    D=[sum(x[k]*v[g[k]] for k in range(4))%p for g in G]
    L={(i,j):[] for i in range(p) if i not in C for j in range(3)}
    R={(i,j):[] for i in C for j in range(8)}
    for i,j in L:
        for g,d in enumerate(D):
            if A[g]==j and (i+d)%p in C:
                r=(i+d)%p,B[g]
                L[i,j].append(r);R[r].append((i,j))
    assert m==sum(map(len,L.values()))==sum(map(len,R.values()))
    return L,R

def quality(line):
    s,z,p,a,b,f,m,da,db=map(int,line.split())
    L,R=graph(line)
    M=maximum(L)
    if M is None:return None
    J={v:{M[r] for r in L[v]} for v in L}
    for u in J:
        for t in J:
            if u in J[t]:J[t]|=J[u]
    return tuple(sorted([len(Z) for Z in {tuple(w for w in J if w in J[v] and v in J[w]) for v in J}],reverse=True))

if __name__=='__main__':
    for p in [11,22,33]:
        seen=Counter()
        for line in Path(f'tmp/layers/full{p}').read_text().splitlines():
            s,z,t,a,b,f,m,da,db=map(int,line.split())
            assert t==p and s==2 and z==3
            L,R=graph(line)
            assert min(map(len,L.values()))>=2 and min(map(len,R.values()))>=2
            is11=not any((f>>i^f>>(i%11))&1 for i in range(p))
            seen[is11,quality(line)]+=1
        print(p,list(seen.items()))
