"""Self-contained vertex verification of I14 and I28. Python 3.10+, stdlib only.
This file uses neither the seven-site library nor the search, group or transfer code.
A pair (a,b) means a + b phi, with phi^2 = 1 + phi.
"""
from itertools import permutations,product
from pathlib import Path
import json,zlib

HERE=Path(__file__).resolve().parent
def vec(v):return tuple((v[i],v[i+1])for i in (0,2,4))
def mul(x,y):
    a,b=x;c,d=y
    return a*c+b*d,a*d+b*c+b*d
def dot(v,w):
    m=[mul(x,y)for x,y in zip(v,w)]
    return tuple(map(sum,zip(*m)))
def cross(v,w):
    def term(i,j):
        a=mul(v[i],w[j]);b=mul(v[j],w[i])
        return (a[0]-b[0],a[1]-b[1])
    return tuple(term(i-2,i-1)for i in range(3))
def sign(t):
    # sign(2a+b+b sqrt(5)); exact by comparison of squares
    a,b=t
    u=2*a+b
    if u*b>=0:return (u+b>0)-(u+b<0)
    return (1 if u>0 else -1)*(1 if u*u>5*b*b else -1)
def check_matrix(M):
    assert len(M)==3
    R=list(map(vec,M))
    for i,j in product(range(3),repeat=2):
        assert dot(R[i],R[j])==(4*int(i==j),0)
    s=dot(cross(R[0],R[1]),R[2])
    assert s in ((8,0),(-8,0))
    return s[0]//8
def frames(n):
    I=set()
    for s,t in product((-1,1),repeat=2):
        v=((0,0),(0,s),(t,0))
        for j in range(3):I.add(v[j:]+v[:j])
    assert len(I)==12
    F=[]
    for H in permutations(sorted(I),3):
        if not all(dot(H[i],H[i-1])==(0,1)for i in range(3)):continue
        orient=dot(cross(H[0],H[1]),H[2])
        # The reference frame ((0,p,1),(0,p,-1),(p,1,0)) has negative determinant.
        assert sign(orient)
        normal=tuple(tuple(map(sum,zip(*row)))for row in zip(*H))
        level=dot(H[0],normal)
        assert {v for v in I if dot(v,normal)==level}==set(H)
        for v in I:
            a,b=dot(v,normal)
            assert sign((level[0]-a,level[1]-b))>=0
        if n==28 or sign(orient)<0:
            F.append(tuple(tuple(k for pair in x for k in pair)for x in H))
    assert len(F)==(120 if n==28 else 60)
    assert len(set(map(frozenset,F)))==20
    return F

def marks(s,n):
    # Extremal cut points of sorted fractional simplex at sums s,s+1, times 6.
    planes=[[(0,0,0)],[(0,0,6),(0,3,3),(2,2,2)],
            [(0,6,6),(3,3,6),(4,4,4)],[(6,6,6)]]
    U=set(planes[s]+planes[s+1])
    if n==14:U|={(x,z,y)for x,y,z in U}
    return sorted(U)

def inverse_target(n):
    # Index the full chamber decomposition by exact sets of vertex numerators.
    # Each coefficient lies between -84 and 84. Encoding as bytes is injective.
    targets=set()
    for a,b,c in frames(n):
        for s in range(3):
            T=marks(s,n)
            offsets=[tuple(x*i+y*j+z*k for i,j,k in zip(a,b,c))for x,y,z in T]
            for x in range(14-s):
                for y in range(14-s-x):
                    for z in range(14-s-x-y):
                        v=tuple(128+6*(x*i+y*j+z*k)for i,j,k in zip(a,b,c))
                        points=b''.join(sorted(bytes(k+l for k,l in zip(v,w))for w in offsets))
                        assert points not in targets
                        targets.add(points)
    assert len(targets)==1379*(120 if n==28 else 60)
    return targets

def apply_placement(M,b,vertices):
    # Inputs and outputs have denominator 84, translations have denominator 14.
    rows=[]
    for j,r in enumerate(M):
        V=vec(r)
        rows.append((tuple(k for a,c in V for k in (a,c)),12*b[2*j]))
        rows.append((tuple(k for a,c in V for k in (c,a+c)),12*b[2*j+1]))
    encoded=[]
    for x,y,z,t,u,v in vertices:
        pt=[]
        for (a0,a1,a2,a3,a4,a5),r in rows:
            w=a0*x+a1*y+a2*z+a3*t+a4*u+a5*v+r
            assert w%2==0
            pt.append(128+w//2)
        encoded.append(bytes(pt))
    return encoded

def main(n):
    doc=json.loads(zlib.decompress((HERE/f'I{n}.json.z').read_bytes()))
    assert doc['parts']==n and doc['vertex_denominator']==84
    assert doc['matrix_denominator']==2 and doc['translation_denominator']==14
    hulls=doc['prototype_hulls']
    moves=doc['placements']
    assert len(hulls)==5910 and len(moves)==n
    index={}
    def identify(v):
        assert len(v)==6 and all(type(i)==int for i in v)
        t=tuple(v)
        return index.setdefault(t,len(index))
    ids=[[identify(v)for v in S]for S in hulls]
    target=inverse_target(n)
    count=len(target)
    signs=[]
    for M,b in moves:
        assert all(len(v)==6 and all(type(k)==int for k in v)for v in M+[b])
        signs.append(check_matrix(M))
        X=apply_placement(M,b,index)
        for s in ids:
            shape=b''.join(sorted(X[i]for i in s))
            assert shape in target
            target.remove(shape)
    assert not target
    assert signs.count(1)==14 and signs.count(-1)==n-14
    print(f'I{n}: {len(hulls)} convex hulls, {len(index)} distinct generating points, '
          f'{signs.count(1)} proper + {signs.count(-1)} reversing, {count} cells matched exactly.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    for n in (14,28):main(n)
