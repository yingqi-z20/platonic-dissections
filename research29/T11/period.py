"""Search affine eleven-phase solutions with large alternating components."""
import itertools,collections,sys
G=list(itertools.permutations(range(4)))
A=[g.index(g[0]^2)-1 for g in G]
B=[2*g.index(1)+(sum(g[i]>g[j] for i in range(4) for j in range(i+1,4))%2) for g in G]
def phase(x,v):
    return [sum(x[i]*v[g[i]] for i in range(4))%11 for g in G]
def graph(v,x,C):
    D=phase(x,v)
    L={(u,a):[] for u in range(11) if u not in C for a in range(3)}
    R={(w,b):[] for w in C for b in range(8)}
    for (u,a),r in L.items():
        for j,d in enumerate(D):
            if A[j]!=a:continue
            w=(u+d)%11
            if w not in C:continue
            r.append((w,B[j]));R[w,B[j]].append((u,a))
    return L,R
def maximum(L):
    M={}
    def visit(u,S):
        for v in L[u]:
            if v in S:continue
            S.add(v)
            if v not in M or visit(M[v],S):
                M[v]=u;return True
        return False
    if not all(visit(u,set()) for u in L):return None
    return M
def metrics(v,x,C):
    L,R=graph(v,x,C)
    if not all(L.values()) or not all(R.values()):return None
    M=maximum(L)
    if not M:return None
    edges={u:{M[b] for b in z} for u,z in L.items()}
    for t in L:
        for s in L:
            if t in edges[s]:edges[s]|=edges[t]
    score=sum(t in edges[s] and s in edges[t] for s in L for t in L)
    n1=sum(len(r)==1 for r in [*L.values(),*R.values()])
    return score,-n1,sum(map(len,L.values()))
def go(v):
    choices=[(0,1,a,b) for a in range(11) for b in range(a,11)]
    choices+=[(0,0,0,0)]
    vals={}
    for x in choices:
        for c,d in itertools.combinations(range(1,11),2):
            C=(0,c,d)
            r=metrics(v,x,C)
            if r:vals[x,C]=r
    if vals:
        best=sorted(vals.items(),key=lambda p:p[1],reverse=True)
        print(v,'nsol',len(vals),'best',best[:1],'most deg',max(vals.values(),key=lambda r:r[1]),'most edges',max(vals.values(),key=lambda r:r[2]))
    else:print(v,'none')
if __name__=='__main__':
    print('old',metrics((-7,2,2,3),(0,1,2,3),(0,1,2)))
    for s in range(11):go((-3*s-1,s,s,s+1))
    go((-3,1,1,1))
