from period import *
C=(0,1,2)
x=(0,1,2,3)
v=(-7,2,2,3)
L,R=graph(v,x,C)
t=[9,11,15,17,21,23,8,10,14,16,20,22,6,7,12,13,18,19,0,1,2,3,4,5]
ph=phase(x,v)
target=lambda c,g:((c+ph[g])%11,B[g])
m={target(u,g):(u,A[g]) for id,g in enumerate(t) for u in [id//3+3]}
assert(len(m)==24)
inv={l:r for r,l in m.items()}
ab={(A[g],B[g]):g for g in range(24)}
d=lambda g:tuple(v[i] for i in G[g])
def delta(a,b):
    g=ab[a[1],b[1]]
    return tuple(p-q for p,q in zip(d(g),d(ab[m[b][1],b[1]])))
E={a:{m[b]:delta(a,b) for b in L[a]} for a in L}
adj={a:set(E[a]) for a in E}
for a in E:
    for b in E:
        if a in adj[b]:adj[b]|=adj[a]
scc={tuple(sorted(b for b in adj[a] if a in adj[b])) for a in E}
parts=sorted(scc,key=lambda s:(-len(s),-s[0][1],s))
idx={u:i for i,S in enumerate(parts) for u in S}
if __name__=='__main__':
    for i,S in enumerate(parts):
        print(i,len(S),'can reach',sorted({idx[u] for u in adj[S[0]]}),S)
    print('colors to convert')
    for c in C:
        slots=[idx[m[c,b]] for b in range(8)]
        need=[[idx[m[target(c,g)]] for g in range(24) if A[g]==a and target(c,g) in m] for a in range(3)]
        print(c,slots,need)
    for c in range(3,11):
        slots=[idx[c,a] for a in range(3)]
        need=[[idx[(c-ph[g])%11,A[g]] for g in range(24) if B[g]==b and (c-ph[g])%11 not in C] for b in range(8)]
        print(c,slots,need)
def cycles(S):
    def rec(cur,path,D):
        for nxt,d in E[cur].items():
            if nxt<path[0] or nxt not in S or nxt==cur:continue
            z=tuple(p+q for p,q in zip(d,D))
            if nxt==path[0]:yield path,z
            elif nxt not in path:yield from rec(nxt,path+(nxt,),z)
    for a in S:yield from rec(a,(a,),(0,0,0,0))
if __name__=='__main__':
    for s in parts[:2]:
        print('cycle counts',collections.Counter(d for c,d in cycles(s)))
