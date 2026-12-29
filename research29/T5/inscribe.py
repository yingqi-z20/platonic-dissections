"""Exact sharp bound for a regular tetrahedron in the rhombic pyramid.
All numerical comparisons use integers. See inscribe.md.
"""
from collections import Counter
from itertools import product

vertices = [(1,1,1), (1,-1,-1), (-1,1,-1), (-1,-1,1)]
walls = list(product((1,2), range(4), range(4), range(4)))
special = [(0,0,0), (1,1,-1), (-1,-1,1)]   # denominators 3


def dot(x, y):
    return x[0]*y[0]+x[1]*y[1]+x[2]*y[2]


def l1(x):
    return sum(map(abs, x))


def diff(x, y):
    return tuple(a-b for a,b in zip(x,y))


def cross(x, y):
    return tuple(x[i-2]*y[i-1]-x[i-1]*y[i-2] for i in range(3))


def numerator(n, c, v):
    """Apply (n^2+c.c) times the rotation with quaternion (n,c)."""
    h = n*n-dot(c,c)
    t = 2*dot(c,v)
    return tuple(h*x+t*y+2*n*z for x,y,z in zip(v,c,cross(c,v)))


def grad(n, c, g, i, j, k):
    """Return n times the gradient of F_gijk at c/n."""
    def part(a, b):
        return tuple(2*(n*z+x*dot(c,b)+y*dot(a,c)-t*dot(a,b))
                     for x,y,t,z in zip(a,b,c,cross(b,a)))
    a = part(vertices[g], diff(vertices[i], vertices[j]))
    b = part(vertices[3], diff(vertices[i], vertices[k]))
    return tuple(3*x+2*y-24*t for x,y,t in zip(a,b,c))


def values(n, c):
    """All dot products times the common denominator."""
    pts = [numerator(n,c,v) for v in vertices]
    return [[dot(w,p) for p in pts] for w in vertices]


def barrier(n, c, v, g, i, j, k):
    """Return n^2 times F_gijk(c/n)."""
    return 3*(v[g][i]-v[g][j])+2*(v[3][i]-v[3][k])-12*(n*n+dot(c,c))


def local(c):
    v = values(3,c)
    active = []
    for wall in walls:
        z = barrier(3,c,v,*wall)
        if z > 0:
            raise ArithmeticError((c,wall,z))
        if z == 0:
            active.append(grad(3,c,*wall))
    # Check the images in barycentric coordinates at the critical rotations.
    n = 9 + dot(c,c)
    rows = v[1:]
    image = set(tuple(3*(r[i]-min(r)) for r in rows) for i in range(4))
    if c == (0,0,0):
        expected = {(0,0,0),(3,0,0),(0,3,0),(0,0,3)}
    else:
        expected = {(3,3,0),(3,0,0),(0,3,0),(1,1,3)}
    if image != {tuple(4*n*s for s in p) for p in expected}:
        raise ArithmeticError((c,image))
    k = 8
    samples = [x for x in product(range(-k,k+1), repeat=3) if max(map(abs,x)) == k]
    margin = min(max(dot(a,x)-l1(a) for a in active) for x in samples)
    if margin*16 <= 111*3*k:
        raise ArithmeticError((c,margin))
    print('center', c, '/ 3, active',len(active),'patches',len(samples),
          'derivative >=',margin,'/',3*k,'image OK')


counts = Counter()


def verify(c, n):
    """Cube with center c/n and radius 1/n in maximum norm."""
    if l1(c) > n+3:
        counts['outside'] += 1
        return
    for s in special:
        if all(16*(abs(3*a-n*b)+3) <= 3*n for a,b in zip(c,s)):
            counts['local'] += 1
            return
    v = values(n,c)
    for g in (1,2):
        i = max(range(4), key=lambda j: 3*v[g][j]+2*v[3][j])
        j = min(range(4), key=v[g].__getitem__)
        k = min(range(4), key=v[3].__getitem__)
        if barrier(n,c,v,g,i,j,k) > l1(grad(n,c,g,i,j,k)) + 111:
            counts['separated'] += 1
            return
    if n >= 2**16:
        raise ArithmeticError((n,c))
    counts['split'] += 1
    for signs in product((-1,1),repeat=3):
        verify(tuple(2*a+b for a,b in zip(c,signs)),2*n)


if __name__ == '__main__':
    for s in special:
        local(s)
    verify((0,0,0),1)
    print('count',dict(sorted(counts.items())))
    print('boxes',sum(counts.values()),'open 0')
