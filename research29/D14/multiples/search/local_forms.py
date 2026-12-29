"""Construct concrete translated patterns with arrow labels, local claims only."""
import branch56 as B
import cube70 as T
import pair56 as M
from masks import *
from functools import lru_cache
D0=B.d
K56=(0,2,3,8,9)
J56=(13,14)
K70=T.DEFK
J70=T.DEFJ
basis=((zero,q,p),(p,zero,q),(q,p,zero),(one,one,one))
@lru_cache(None)
def multiply(i,j):
    return F.index(tuple(F[i][a]for a in F[j]))
def data56():
    out={}
    for sites,L,R in B.diagrams(K56,J56):
        for i,g in enumerate(F):
            if undir(act(g,R[4]))!=undir(basis[3]):continue
            col=[act(g,r) for r in R]
            if not all(undir(x) in {undir(y)for y in basis[:3]}for x in col[:4]):continue
            w=[]
            for a in col:
                w.append(tuple(int(neg(a)==b)-int(a==b)for b in basis))
            d,s,r0,r1,r2=w
            assert r0==r1 or r0==neg(r1)
            # 6-site core; put its marked Q2 at the origin.
            S=[(0,)*4,d,s,M.add(d,s),r0,M.add(d,r1),M.add(s,r2)]
            V=[M.sub(x,s)for x in S]
            U=frozenset(v[:3]for v in V[:-1])
            if (U,r2[3])not in out:
                out[U,r2[3]]={v:tuple(multiply(i,t)for t in x)for v,x in zip(V,L)}
    return out
def data70():
    out={}
    for a,b,H,L,g in T.packets():
        i=F.index(g)
        sites=T.vertices(a,b)
        if T.normalize(sites) in out:continue
        P=[multiply(i,j)for j in H]
        rows=[P,(),(),()]+[tuple(multiply(j,l)for l in x)for j,x in zip(P,L)]
        out[T.normalize(sites)]={v:tuple(y)for v,y in zip(sites,rows)}
    return out
def placement(proj,S):
    return tuple(i for i,h in enumerate(proj) if h.index(0) in S)
def verify(V,coord,K,J):
    assert len(V)==7
    hit={coord(v):[]for v in V}
    assert len(hit)==7
    for v,T0 in V.items():
        x=coord(v)
        for t in T0:
            y=M.add(x,act(F[t],D0))
            h=F[t]
            inv=F.index(tuple(h.index(j)for j in range(len(h))))
            hit[x].extend(multiply(k,inv)for k in K)
            hit[y].extend(multiply(j,inv)for j in J)
    assert all(sorted(m)==list(range(120))for m in hit.values())
def coord56(v):
    return tuple(sum((Z(i)*b for i,b in zip(v,row)),zero)for row in zip(*basis))
def coord70(v):return tuple(map(Z,v))
def test():
    for data,coord,proj0,mask in [(data56(),coord56,proj,(K56,J56)),(data70(),coord70,T.P,(K70,J70))]:
        K,J=[placement(proj0,s)for s in mask]
        print('labels',len(K),len(J),'forms',len(data),flush=True)
        for V in data.values():verify(V,coord,K,J)
        if coord is coord56:
            print('subset',len(M.C),len(data.keys()&set(product(M.C,[-1,1]))))
            print('example',next(iter(data.values())))
if __name__=='__main__':test()
