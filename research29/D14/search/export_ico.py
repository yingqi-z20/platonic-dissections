"""Produce compressed, explicit, exact convex-hull coordinates and all placement matrices."""
from pathlib import Path
import sys,json,zlib
from itertools import product,combinations
path=Path(__file__).resolve().parent
sys.path.insert(0,str(path.parent))
from check_d14 import G,K,J,A,Z,zero
from check import data,action
from check_proper import pre,ix,U
from verify import neg
def enc(v):
    return [i for t in v for i in (t.a,t.b)]
def invert(g):
    return tuple(ix[neg(U[i])]for i in g)
def pos(g,shift):
    e=[[Z(2*int(i==j))for i in range(3)]for j in range(3)]
    columns=[action(g,tuple(t))for t in e]
    return [list(map(enc,zip(*columns))),enc(action(g,A[0]))if shift else [0]*6]
def templates():
    ico=data('ico')
    S=ico['S12']
    T=ico['T14']+[[i,x,y,z+2]for i,x,y,z in S]
    U=[[i,x,y+4,z]for i,x,y,z in ico['W9']]+[[i,x+3,y+2,z]for i,x,y,z in ico['R8']]
    lib=data('seven')[0]
    ids={tuple(map(tuple,S)):i for i,(S,h)in enumerate(lib)}
    for j,a,b,c,x,y,z in json.loads((path/'S13splitpermute.json').read_text()):
        assert (a,b,c)in ((0,1,2),(1,2,0),(2,0,1))
        u=tuple(sorted((v[a],v[b],v[c])for v in lib[j][0]))
        U.append([ids[u],x,y,z])
    assert len(S)==52 and len(U)==65 and len(T)==80
    return [T,U,S]
def source():
    lib=data('seven')[0]
    for band,T in enumerate(templates()):
        used=set()
        for idx,x,y,z in T:
            S,H=lib[idx]
            for (u,v,w),hs in zip(S,H):
                t=(x+u,y+v,z+w)
                assert t not in used
                used.add(t)
                for h in hs:yield band,t,[pre(G[h],d)for d in A]
        assert used=={v for v in product(range(14),repeat=3)if sum(v)<14-band}
def phases(band,n):
    corners=[(0,0,0),(0,0,6),(0,6,6),(6,6,6)]
    R=set()
    for i,j in combinations(range(4),2):
        for k in (band,band+1):
            if i<=k<=j:
                v=tuple((x*(j-k)+y*(k-i))//(j-i)for x,y in zip(corners[i],corners[j]))
                R.add(v)
                if n==14:R.add((v[0],v[2],v[1]))
    return sorted(R)
def export(n):
    positions=[pos(g,r)for r,L in enumerate((K,J))for u in L for g in ([u,invert(u)]if n==28 else[u])]
    cells=[]
    for b,t,directions in source():
        points=[]
        for u in phases(b,n):
            coeff=[Z(6*x+y)for x,y in zip(t,u)]
            points.append(enc([sum((a*b for a,b in zip(row,coeff)),zero)for row in zip(*directions)]))
        cells.append(points)
    assert len(cells)==5910
    doc={'parts':n,'vertex_denominator':84,'matrix_denominator':2,'translation_denominator':14,
         'placements':positions,'prototype_hulls':cells}
    f=path/f'I{n}.json.z'
    f.write_bytes(zlib.compress(json.dumps(doc,separators=(',',':')).encode(),9))
    print(f,'hulls',len(cells),'bytes',f.stat().st_size,flush=True)
if __name__=='__main__':
    for n in (14,28):export(n)
