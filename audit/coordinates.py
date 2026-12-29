"""Check the exported 3D solids directly, without reading the flags or their code.

The oriented boundary is compared as a chain. Within each plane, take
boundaries again and split collinear edges implicitly at their endpoints.
See audit/README.md for the reasoning. All operations are exact.
"""
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from math import gcd, prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def dot(u, v):
    return u[0]*v[0] + u[1]*v[1] + u[2]*v[2]


def sub(u, v):
    return (u[0]-v[0], u[1]-v[1], u[2]-v[2])


def cross(u, v):
    a, b, c = u
    x, y, z = v
    return (b*z-c*y, c*x-a*z, a*y-b*x)


def primitive(u):
    h = gcd(*u)
    assert h
    return tuple(x//h for x in u)


def normal(a, b, c):
    return cross(sub(b, a), sub(c, a))


def skin(points, table):
    """Reject any unpaired interior face of the purported hull."""
    count = Counter()
    for ids in table:
        assert len(set(ids)) == 4
        for i, j, k in combinations(ids, 3):
            a, b, c = sorted((points[i], points[j], points[k]))
            fourth = points[next(x for x in ids if x not in (i, j, k))]
            side = dot(normal(a, b, c), sub(fourth, a))
            assert side
            count[a, b, c] += 1 if side < 0 else -1
    assert count
    for (a, b, c), weight in count.items():
        if not weight:
            continue
        assert abs(weight) == 1
        if weight < 0:
            b, c = c, b
        n = normal(a, b, c)
        assert all(dot(n, sub(v, a)) <= 0 for v in points)
        yield a, b, c


def boundary(faces):
    """Sum all oriented triangle edges within each unoriented plane."""
    residual = Counter()
    for (a, b, c), weight in faces.items():
        if not weight:
            continue
        n = primitive(normal(a, b, c))
        plane = (n, dot(a, n))  # a < b < c, so normalize the sign explicitly
        if n < (0, 0, 0):
            plane = (tuple(-x for x in n), -dot(a, n))
        for u, v in ((a, b), (b, c), (c, a)):
            direction = primitive(sub(max(u, v), min(u, v)))
            line = (plane, direction, cross(u, direction))
            residual[line, u] -= weight
            residual[line, v] += weight
    assert not any(residual.values()), "oriented boundary differs from the solid"


def union_faces(faces, tri, sign):
    a, b, c = tri
    parity = (a > b) + (b > c) + (a > c)
    key = tuple(sorted(tri))
    faces[key] += sign * (-1)**parity
    if faces[key] == 0:
        del faces[key]


def contacts(triangles, size):
    buckets = defaultdict(lambda: ([], []))
    parent = list(range(size))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for index, tri in triangles:
        n = primitive(normal(*tri))
        side = n < (0, 0, 0)
        if side:
            n = tuple(-x for x in n)
        # Omit a coordinate whose normal component is nonzero.
        omit = next(j for j, x in enumerate(n) if x)
        uv = tuple((v[(omit+1)%3], v[(omit+2)%3]) for v in tri)
        if side:
            uv = uv[::-1]
        bounds = tuple((min(row), max(row)) for row in zip(*uv))
        buckets[n, dot(n, tri[0])][side].append((index, bounds, uv))

    def separated(t, s):
        for (x, y), (u, v) in zip(t, t[1:]+t[:1]):
            if all((u-x)*(b-y) <= (v-y)*(a-x) for a, b in s):
                return True
        return False

    joins = 0
    for pos, neg in buckets.values():
        for i, ((x, X), (y, Y)), a in pos:
            for j, ((u, U), (v, V)), b in neg:
                if x >= U or u >= X or y >= V or v >= Y:
                    continue
                r, s = root(i), root(j)
                if r != s and not separated(a, b) and not separated(b, a):
                    parent[s] = r
                    joins += 1
    assert joins == size-1, (joins, size)
    return joins


def check(name):
    src = ROOT/'research29/main/T8/coordinates.json' if name == 'T8' else ROOT/'connected'/'examples'/(name+'.json')
    obj = json.loads(src.read_text())
    p, k, n, d = obj['poly'], obj['k'], obj['N'], obj['denominator']
    assert name == p+str(k) and len(obj['maps']) == k and n > 0 and d > 0
    assert type(n) is type(d) is int and p in ('T', 'O')
    if p == 'T':
        vertices = [tuple(t*n*d//2 for t in row) for row in product([-1,1], repeat=3)
                    if prod(row) == 1]
        assert n*d % 2 == 0
    else:
        vertices = [tuple(t*n*d*(i == j) for i in range(3)) for j in range(3) for t in (1,-1)]
    faces = Counter()
    for a, b, c in combinations(vertices, 3):
        u = normal(a, b, c)
        dist = dot(a, u)
        if dist:
            union_faces(faces, (a, b, c), -1 if dist > 0 else 1)
    assert len(faces) == (4 if p == 'T' else 8)
    cells = obj['cells']
    tris = []
    for i, vs in enumerate(cells):
        assert all(len(v) == 3 and all(type(x) is int for x in v) for v in vs)
        tris.extend((i,t) for t in skin(list(map(tuple, vs)), obj['tetrahedra']))
    assert len(tris) == 8*len(cells)
    joins = contacts(tris, len(cells))
    points = {v for _, tri in tris for v in tri}
    proper = 0
    for m, offset in obj['maps']:
        assert len(m) == 3 and all(len(v) == 3 and all(type(x) is int for x in v)
                                   for v in [*m, offset])
        assert all(dot(u, v) == int(i == j) for i,u in enumerate(m) for j,v in enumerate(m))
        det = dot(m[0], cross(m[1], m[2]))
        proper += det == 1
        image = {v:tuple(dot(u, v) + d*t for u,t in zip(m,offset)) for v in points}
        for _, (a,b,c) in tris:
            union_faces(faces, (image[a], image[b], image[c]), det)
    assert proper == (8 if name == "T16" else k)
    boundary(faces)
    print(f"PASS {name}: {proper}/{k} proper, {len(cells)} cells, {joins} positive-area joins,"
          f" {len(tris)*k} oriented triangles, zero boundary difference.", flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Use Python without -O")
    for case in ("T8", "T16", "T15", "O96"):
        check(case)
