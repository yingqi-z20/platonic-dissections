"""Small exact calculations for six.md. Standard library, no search solver."""
from collections import Counter
from itertools import combinations, product
from math import gcd
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'golden'))
from verify import I, D, Z, zero, one, p, q, neg, dot, cross, sub, plus
from check_proper import G, V, action, flat


def norm(x):
    return x.a*x.a+x.a*x.b-x.b*x.b


def coords(v):
    x,y,z=v
    return x,(y-p*x).half(),(z-q*x).half()


def scale(s,v):
    return tuple(s*x for x in v)


def mod(v,l):
    return tuple(t%l for x in v for t in (x.a,x.b))


def geometric():
    assert len(G)==60 and len(V)==30
    corners=[v for v in V if flat(v)<flat(neg(v))]
    assert len(corners)==15
    for W,edge in ((D,q+q),(I,Z(2))):
        E=[sub(a,b) for a,b in combinations(W,2) if dot(sub(a,b),sub(a,b))==edge*edge]
        assert len(E)==30
        assert all(any(cross(x,y)==(zero,)*3 for y in corners) for x in E)
        assert all(any(cross(x,y)==(zero,)*3 for x in E) for y in corners)
    N=Counter(gcd(*map(norm,cross(x,y))) for x,y in combinations(corners,2))
    assert N=={4:102,16:3}
    # H is the Z[phi]-span of (1,p,q),(0,2,0),(0,0,2).
    for v in V:
        x,y,z=coords(v)
        assert v==(x,p*x+y+y,q*x+z+z)
    classes={min(mod(scale(u,coords(v)),2) for u in (one,p,q)) for v in corners}
    assert len(classes)==15 and (0,)*6 not in classes
    print('15 edge directions. GCD of minor norms:',dict(N),'. Modulo 2: 15 distinct lines.')


def dot3(x,y):
    return sum(a*b for a,b in zip(x,y))%3


def canon(x):
    return min(x,tuple(-a%3 for a in x))


def matrix(g):
    # Half of a root gives the image of each coordinate unit vector.
    axes=[(Z(2),zero,zero),(zero,Z(2),zero),(zero,zero,Z(2))]
    return [tuple(2*t%3 for t in mod(scale(z,action(g,v)),3))
            for v in axes for z in (one,p)]


def apply(A,v):
    return canon(tuple(dot3(w,v) for w in zip(*A)))


def covers(U,points):
    # The first column is fixed up to a common symmetry.
    # A set of at most 6 directions is sufficient, repetitions ignored.
    m=[sum((dot3(x,b)!=0)<<i for i,x in enumerate(points)) for b in U]
    def search(t,c):
        if not c:
            yield t
            return
        if len(t)<6:
            for i in range(t[-1]+1,len(U)):
                yield from search(t+(i,),c&m[i])
    return list(search((0,),m[0]))


def exception(U):
    # The six columns in the one exceptional pattern, up to scalar and sign.
    choices=set()
    for a,b in ((0,1),(1,0),(1,1),(1,2)):
        pattern=set()
        for k in range(3):
            for s in (1,-1):
                v=(0,1,s)
                v=v[k:]+v[:k]
                pattern.add(canon(tuple(x*t%3 for x in v for t in (a,b))))
        choices.add(frozenset(pattern))
    assert frozenset(U) in choices
    # Their ambient span meets the (1,p,q) line only in zero.
    image={tuple(sum(a*b for a,b in zip(row,c))%3 for row in zip(*U))
           for c in product(range(3),repeat=6)}
    e=(one,p,q)
    line={mod(scale(Z(a,b),e),3) for a,b in product(range(3),repeat=2)}
    assert len(image)==27 and len(line)==9 and image&line=={(0,)*6}
    rows={tuple(dot3(v,x) for x in U) for v in product(range(3),repeat=6)}
    assert len(rows)==27
    # Every nonzero coset contains a vector with all entries nonzero.
    cosets={min(tuple((x+y)%3 for x,y in zip(w,v)) for v in rows)
            for w in product((1,2),repeat=6)}
    assert len(cosets)==26 and (0,)*6 not in cosets


def ternary():
    points=sorted({canon(x) for x in product(range(3),repeat=6) if any(x)})
    assert len(points)==364
    assert all(any(dot3(x,mod(v,3))==dot3(x,mod(scale(p,v),3))==0 for v in V)
               for x in points)
    mats=list(map(matrix,G))
    seen=set()
    counts=Counter()
    for a in points:
        if a in seen:
            continue
        U=sorted({apply(m,a) for m in mats})
        assert not seen.intersection(U) and U[0]==a
        seen.update(U)
        bad=covers(U,points)
        counts[len(U),len(bad)]+=1
        for t in bad:
            assert len(t)==6
            exception([U[i] for i in t])
    assert len(seen)==364
    print('Mod 3: projective orbit size and exceptions per orbit:',dict(counts))
    assert sum(a*n for (a,b),n in counts.items())==364
    assert sum(b*n for (a,b),n in counts.items())==4
    print('All four exceptions meet the lifted criterion.')


def main():
    if not __debug__:
        raise SystemExit('Run with Python assertions enabled.')
    geometric()
    ternary()


if __name__=='__main__':
    main()
