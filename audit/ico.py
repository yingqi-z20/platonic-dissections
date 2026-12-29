"""Independent inverse incidence test for I14 and I28. Only Python integers are used."""
from collections import Counter, defaultdict
from itertools import permutations, product
import json
from pathlib import Path
import zlib

ROOT = Path(__file__).resolve().parents[1]
ZERO, ONE, PHI = (0, 0), (1, 0), (0, 1)


def mul(a, b):
    x, y = a
    u, v = b
    return x*u + y*v, x*v + y*u + y*v


def sign(x):
    a, b = x
    a = 2*a + b
    if a*b < 0:
        return (1 if a*a > 5*b*b else -1) * (1 if a > 0 else -1)
    return (a+b > 0) - (a+b < 0)


def dot(v, w):
    a = b = 0
    for i in (0, 2, 4):
        x, y, s, t = v[i], v[i+1], w[i], w[i+1]
        a += x*s + y*t
        b += x*t + y*s + y*t
    return a, b


def determinant(rows):
    a = b = 0
    for i, j, k in permutations(range(3)):
        x, y = mul(mul(rows[0][2*i:2*i+2], rows[1][2*j:2*j+2]), rows[2][2*k:2*k+2])
        s = 1 if (j-i) % 3 == 1 else -1
        a += s*x
        b += s*y
    return a, b


def frames():
    pts = set()
    for u, v in product((-1, 1), repeat=2):
        w = (0, 0, 0, u, v, 0)
        pts.update(w[i:] + w[:i] for i in (0, 2, 4))
    triangles = []
    for x, y, z in permutations(sorted(pts), 3):
        if dot(x, y) == dot(y, z) == dot(z, x) == PHI:
            f = (x, y, z)
            n = tuple(map(sum, zip(*f)))
            a, b = dot(x, n)
            assert sign((a, b)) > 0
            assert all(sign((a-dot(p,n)[0], b-dot(p,n)[1])) > 0 for p in pts-set(f))
            triangles.append(f)
    assert len(pts) == 12 and len(triangles) == 120
    # All faces found: 20 triangular facets attain 2V-4. Every flag defines an
    # isometry by its Gram matrix. Track d by its three dot products with a flag.
    normals = {tuple(map(sum, zip(*f))) for f in triangles}
    assert len(normals) == 20 and tuple((1, 1)*3) in normals
    assert all(dot(n, n) == dot((1, 1)*3, (1, 1)*3) for n in normals)
    def key(f, p):
        return tuple(dot(v, p) for v in f)
    ref = triangles[0]
    signatures = {key(ref, p) for p in pts}
    orbit = Counter()
    for f in triangles:
        assert {key(f, p) for p in pts} == signatures
        images = [p for p in normals if key(f, p) == key(ref, (1, 1)*3)]
        assert len(images) == 1
        orbit[images[0], sign(determinant(f))*sign(determinant(ref))] += 1
    assert len(orbit) == 40 and set(orbit.values()) == {3}
    assert sum(dot(ONE*3, v) == (1, 1) for v in pts) == 3
    print('PASS 120 flags, 20 dual vertices, 3 proper + 3 reversing maps to each vertex')
    return triangles


def phases(layer, both):
    # Vertices of a sorted phase chamber cut at two adjacent integer levels.
    # An interior value can occur in one block only, by the active equalities.
    out = set()
    for x, y, z in product(range(7), repeat=3):
        if x <= y <= z and x+y+z in (6*layer, 6*(layer+1)) and len({x,y,z}-{0,6}) <= 1:
            out.add((x,y,z))
            if both:
                out.add((x,z,y))
    return sorted(out)


def targets(k, triangles):
    for f in triangles:
        if k == 14 and sign(determinant(f)) > 0:
            continue
        for s in range(3):
            offsets = [tuple(x*a + y*b + z*c for a,b,c in zip(*f))
                       for x,y,z in phases(s, k == 14)]
            for i in range(14-s):
                for j in range(14-s-i):
                    for l in range(14-s-i-j):
                        base = tuple(6*(i*a + j*b + l*c) for a,b,c in zip(*f))
                        yield [tuple(a+b for a,b in zip(base, delta)) for delta in offsets]


def verify(k, triangles):
    data = json.loads(zlib.decompress((ROOT/f'research29/D14/ico/I{k}.json.z').read_bytes()))
    assert data['parts'] == len(data['placements']) == k
    assert [data[x+'_denominator'] for x in ('vertex','matrix','translation')] == [84,2,14]
    def vec(v):
        assert len(v) == 6 and all(type(a) is int for a in v)
        return tuple(v)
    hulls = {frozenset(map(vec, h)) for h in data['prototype_hulls']}
    assert len(hulls) == len(data['prototype_hulls']) == 5910
    vertices = set.union(*(set(h) for h in hulls))
    # Only index points. For each target pull back the entire list to the
    # prototype under every rigid motion that can account for its first point.
    inv, hits = [], defaultdict(list)
    proper = 0
    for j, (m, t) in enumerate(data['placements']):
        m, t = tuple(map(vec, m)), vec(t)
        assert len(m) == 3 and all(dot(x,y) == (4*(u == v), 0)
                                    for u,x in enumerate(m) for v,y in enumerate(m))
        det = determinant(m)
        assert det in [(8,0), (-8,0)]
        proper += det == (8,0)
        back = {}
        for v in vertices:
            raw = tuple(a for row in m for a in dot(row, v))
            assert all(a % 2 == 0 for a in raw)
            image = tuple(a//2 + 6*b for a,b in zip(raw,t))
            hits[image].append(j)
            back[image] = v
        assert len(back) == len(vertices)
        inv.append(back)
    assert proper == 14
    remaining = [set(hulls) for _ in inv]
    total = 0
    for target in targets(k, triangles):
        matches = []
        for j in hits.get(target[0], ()):
            pre = frozenset(map(inv[j].get, target))
            if pre in hulls:
                matches.append((j,pre))
        assert len(matches) == 1
        j, pre = matches[0]
        remaining[j].remove(pre)
        total += 1
    assert total == 5910*k and not any(remaining)
    print(f'PASS I{k}: {len(vertices)} points, {proper}/{k} proper, {total} unique preimages')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled')
    faces = frames()
    for count in (14,28):
        verify(count, faces)
