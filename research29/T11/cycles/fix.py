"""Adjust the matching of each fixed wall, without changing any site type."""
from edge import *
from itertools import product
def cycles(h):
    t=h.T;i=h.i
    def tail(u,g):return (u[0]+t.D[g][i],(u[1]+t.dc[g])%t.p,B[g])
    L={(x,c,A[g]):g for (x,c),es in h.rows.items() for g in es}
    R={tail(u,g):u for u,g in L.items()}
    assert len(R)==len(L)
    J={u:[] for u in L}
    for u,e in L.items():
        for g in range(24):
            if A[g]!=u[2] or g==e:continue
            v=R.get(tail(u,g))
            if v:J[u].append((v,g,sub(t.D[g],t.D[L[v]])))
    opts={(0,)*4:[]}
    for a in J:
        inf={a:(None,None,(0,)*4)};queue=[a]
        for u in queue:
            for v,g,d in J[u]:
                s=add(inf[u][2],d)
                if v not in inf:inf[v]=(u,g,s);queue.append(v)
                elif v==a and s not in opts:
                    seq=[(u,g)];b=u
                    while b!=a:
                        b,l,_=inf[b];seq.append((b,l))
                    opts[s]=seq[::-1]
    return opts
def compatible(L,H):
    def ok(i,j,x,y):
        r=frozenset({i,j})
        c={(0,1):(1,7),(0,2):(11,9),(0,3):(1,7),(1,2):(3,5),(1,3):(11,2),(2,3):(1,4)}
        g,m=c[min(i,j),max(i,j)]
        return (x[j]+y[i]-m*g)%(11*g)==0
    for x in L[0]:
        for y in L[1]:
            if not ok(0,1,x,y):continue
            for z in L[2]:
                if not ok(0,2,x,z) or not ok(1,2,y,z):continue
                for w in L[3]:
                    if all(ok(i,3,v,w) for i,v in enumerate((x,y,z))):
                        row=x,y,z,w
                        yield sum(len(L[i][v]) for i,v in enumerate(row)),row
def save(h,seq,path):
    t=h.T
    val=[]
    for x in range(h.w):
        for c in range(t.p):
            if h.isB(x,c):val.append('.')
            else:
                a=['-']*3
                for g in h.rows[x,c]:a[A[g]]=chr(65+g)
                val.append(''.join(a))
    for (x,c,k),g in seq:
        assert A[g]==k
        a=x*t.p+c
        v=val[a];assert len(v)==3 and v[k]!='-'
        val[a]=v[:k]+chr(65+g)+v[k+1:]
    Path(path).write_text(''.join(v+('\n' if j%100==99 else '') for j,v in enumerate(val))+'\n')
    q=Wall(t,h.i,path,h.w);q.check();return q
if __name__=='__main__':
    t,H=walls()
    L=[cycles(h) for h in H]
    print([len(q) for q in L],flush=True)
    p=sorted(compatible(L,H))
    print(len(p),p[:2],flush=True)
    if p:
        K=[save(h,L[i][p[0][1][i]],'tmp/layers/r1112_%d_36.sol'%i) for i,h in enumerate(H)]
        for i,j in combinations(range(4),2):
            e=Edge(t,K,i,j,43)
            print(i,j,e.g,[e.deficit(u)%11 for u in range(e.g)],flush=True)
