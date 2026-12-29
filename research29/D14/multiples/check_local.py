"""Solver-independent checks for the auxiliary 56/70 patterns and full strips."""
from pathlib import Path
import sys,json,zlib
from itertools import product, combinations, permutations
from functools import lru_cache
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from check_d14 import D,I,G,q,p,Z,zero,one,dot,a
from check_proper import U,ix
from verify import roots,axes,neg,cross

F=G+[tuple(ix[neg(U[i])]for i in g)for g in G]
def key(v):return tuple((x.a,x.b)for x in v)
def axis(v):return min(v,neg(v),key=key)
root_axes=sorted({axis(v)for v in roots|axes},key=key)
ico=sorted(I,key=key)
def add(u,v):return tuple(x+y for x,y in zip(u,v))
def sub(u,v):return tuple(x-y for x,y in zip(u,v))
def normal(V):
    m=tuple(map(min,zip(*V)))
    return tuple(sorted(sub(v,m)for v in V))
D0=(zero,q,p)
E=(one,)*3
B56=(D0,(p,zero,q),(q,p,zero),E)
B70=((1,1,1),(1,-1,-1),(-1,1,-1))
axes2=[tuple(Z(2*int(i==j))for i in range(3))for j in range(3)]
@lru_cache(None)
def direction(h):
    return tuple(sum((U[F[h][ix[e]]][j]*x for x,e in zip(D0,axes2)),zero).half()for j in range(3))
def phys56(v):
    assert len(v)==4
    return tuple(sum((x*Z(k)for x,k in zip(row,v)),zero)for row in zip(*B56))
def phys70(v):
    assert len(v)==3
    return tuple(map(Z,v))
def coord70(v):
    x,y,z=v
    m=((x+y)//2,(x-z)//2,(y-z)//2)
    assert tuple(sum(a*b for a,b in zip(m,row))for row in zip(*B70))==v
    return m
@lru_cache(None)
def labels(n):
    if n==56:
        L=root_axes; idx=axis; k=(0,2,3,8,9); j=(13,14)
    else:
        L=ico;idx=lambda x:x;k=(3,4,7,8);j=(0,1,8)
    slot=[L.index(idx(U[g.index(ix[L[0]])]))for g in F]
    def M(S):
        perms=[g for g,x in zip(F,slot)if x in S]
        def hit(h):
            inv=[F[h].index(i)for i in range(len(U))]
            return frozenset(F.index(tuple(t[i]for i in inv))for t in perms)
        return [hit(h)for h in range(120)]
    K,J=M(k),M(j)
    assert (len(K[0]),len(J[0]))==(40,n-40)
    return K,J
def verify(n,entries):
    K,J=labels(n)
    phys=phys56 if n==56 else phys70
    charts=[]
    for entry in entries:
        assert len(entry)==7
        V=[tuple(v)for v,h in entry]
        hits={phys(x):[]for x in V}
        assert len(hits)==7
        for m,H in entry:
            x=phys(m)
            assert all(type(i)==int for i in m)
            for h in H:
                assert type(h)==int and 0<=h<120
                y=add(x,direction(h))
                hits[x].extend(K[h])
                hits[y].extend(J[h])
        assert all(sorted(s)==list(range(120))for s in hits.values())
        charts.append(frozenset(V))
    assert len(set(charts))==len(entries)==(192 if n==56 else 336)
    print(f'{n}: {len(entries)} forms, {len(entries)*7*120} labels passed.')
    return set(charts)

STRIP={
 2:[(0,13649),(0,2734)],
 3:[(0,823873),(0,4268186),(0,150820),(6,1706276),(7,37465),(9,4272274),
    (10,9652228),(14,819785),(17,4268186),(18,215332),(21,819785),
    (24,149812),(25,2462209),(26,5833858),(30,1722404),(33,37465),
    (35,34415618),(37,149798),(39,300553),(43,1722628),(44,533654),
    (46,819785),(50,17601025),(50,149812),(53,4284562),(56,1722628),
    (57,299713),(61,35202050),(63,1181990),(64,45641)]}
def verify_strip(U):
    for layers,records in STRIP.items():
        library=set()
        for V in U:
            for shift in range(layers):
                T=[(x+2*y-3*z,j+shift)for x,y,z,j in V]
                if not all(0<=s<layers for u,s in T)or len(set(T))!=7:continue
                b=min(u for u,s in T)
                library.add(sum(1<<(layers*(u-b)+s)for u,s in T))
        got=0
        for pos,w in records:
            assert w in library
            covered=w<<(pos*layers)
            assert not got&covered
            got|=covered
        n=7 if layers==2 else 70
        assert got==(1<<(n*layers))-1
        print('56 strip:',layers,'layers of width',n,',',len(records),'marked cores passed.')
def box(lib,witness,dims):
    V=set()
    for j,*c in witness:
        for v in lib[j]:
            t=add(v,c)
            assert t not in V
            V.add(t)
    assert V==set(product(*map(range,dims)))
def pairs56(U):
    for i in range(3):
        assert sum((v[i]for v in B56[:3]),zero)==a
    assert dot(B56[0],cross(B56[1],B56[2])).sign()
    assert (a-Z(2)).sign()==(Z(3)-a).sign()==1
    C={s:set()for s in (-1,1)}
    for V in U:
        T=frozenset(x[:3]for x in V if x[3]==0)
        assert len(T)==6 and (0,0,0)in T
        x,=V-{v+(0,)for v in T}
        assert x[:3]==(0,0,0)
        C[x[3]].add(T)
    assert C[1]==C[-1]and len(C[1])==96
    generated=set()
    for perm in permutations(range(3)):
        for s,t,u,v in product((-1,1),repeat=4):
            W=[(0,-t,0),(s,-t,0),(0,0,0),(s,0,0),(0,-t,u),(s,-t,v)]
            generated.add(frozenset(tuple(a[i]for i in perm)for a in W))
    assert generated==C[1]
    library=set()
    for X in C[1]:
        for T in C[-1]:
            # Pair marked sites at 0 and y. All other five sites have to coincide.
            x=next(x for x in X if any(x))
            for y in {sub(x,t)for t in T}-X:
                Z0={add(t,y)for t in T}
                if (0,0,0)in Z0:continue
                if X|{y}!=Z0|{(0,0,0)}:continue
                library.add(normal(X|Z0))
    cube=set(product(range(2),repeat=3))
    assert len(library)==8 and all(normal(cube-{x})in library for x in cube)
    print('56: exactly eight congruent two-sheet supports (cube minus any one point).')

def blocked56(U,layers):
    # Sweep 2 x 2 sections; a single tile may advance at most two sections.
    tiles=set()
    for V in U:
        for j in range(layers):
            mins=list(map(min,zip(*V)))
            a,b,c,d=(max(x[i]for x in V)-mins[i] for i in range(4))
            assert a>=1 and b>=1 and d==1
            if a>1 or b>1 or j+d>=layers:continue
            w=0
            for x in V:
                t,u,v,s=sub(x,mins)
                w|=1<<(t+2*(u+2*(j+s+layers*v)))
            assert w.bit_count()==7
            tiles.add(w)
    rate=4*layers
    mask=(1<<rate)-1
    @lru_cache(None)
    def fill(v):
        if (v&mask)==mask:return frozenset([v>>rate])
        bit=(v+1)&~v
        return frozenset(b for t in tiles if t&bit and not (t&v)for b in fill(v|t))
    active={0}
    history=[]
    for i in range(8):
        active={b for v in active for b in fill(v)}
        assert 0 not in active
        history.append(len(active))
        if not active:break
    assert not active
    print('56: blocked 2x2 pillar with',layers,'sheets, reachable frontier sizes',history)
def cone70():
    P=[(zero,p,one),(one,zero,p),(p,one,zero)]
    Q=[cross(P[i-2],P[i-1])for i in range(3)]
    assert all(dot(t,w).sign()==int(i==j)for i,t in enumerate(P)for j,w in enumerate(Q))
    inside=lambda v:all(dot(v,w).sign()>=0 for w in Q)
    assert [s for s in D if inside(s)]==[E]
    K,J=labels(70)
    rays=[i for i in range(120)if direction(i)==E]
    M=[i for i in range(120)if i not in rays and inside(sub(E,direction(i)))]
    assert {direction(i)for i in M}==set(map(neg,B56))
    possible=set()
    for i,j,k in combinations(rays,3):
        if len(K[i]|K[j]|K[k])!=120:continue
        for h in range(120):
            if len(J[i]|J[j]|J[k]|J[h])==120:
                possible.add(direction(h))
                assert h not in M and h not in rays
    assert possible and all(dot(w,E)==-one for w in possible)
    print('70: apex obstruction for the specified masks and face cone passed.')
def main():
    if not __debug__:raise SystemExit('Run without -O')
    assert len(set(F))==120 and {direction(h)for h in range(120)}==D
    A,B=json.loads(zlib.decompress((HERE/'local.z').read_bytes()))
    U=verify(56,A);V=verify(70,B)
    verify_strip(U);pairs56(U)
    for d in (2,3):blocked56(U,d)
    lib=sorted({normal([coord70(t)for t in S])for S in V})
    assert len(lib)==336
    box(lib,[(192,0,0,2),(3,0,0,0),(307,0,0,0),(260,0,2,0),(96,0,2,1),
             (223,0,1,3),(207,0,1,5),(198,0,0,4)],(2,4,7))
    assert any({2*x+y for x,y,z in S}==set(range(7))for S in lib)
    print('70: 2 by 4 by 7 pillar and seven consecutive levels passed.')
    cone70()
if __name__=='__main__':main()
