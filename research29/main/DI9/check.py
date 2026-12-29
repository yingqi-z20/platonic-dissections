"""Independent of SAT libraries. Verify the cube rules, rods and all larger witnesses."""
from model import *
from collections import Counter
import json
import zlib


def local():
    count = pairs = junctions = 0
    stats = Counter()
    for p in P:
        ok = cube(p).cover
        for f in F:
            assert len(arm(p, f, 1)) >= 7
            assert len(arm(p, f, 2)) == 8
            for k in (1, 2):
                for x in ports(p, f, k):
                    y = across(x, f)
                    assert y in ports(p, f ^ 1, 3-k)
                    abs_y = beyond(x, (0,) * 6, f)
                    a, b, c = x[::-1] + abs_y
                    assert all(colour(t,p) >= 0 for t in (a,b,c))
                    assert any(set(t) == {a,b,c} for t in rods(b, p))
                common = [x for x in fixed(p, f, k) if across(x, f) in fixed(p, f^1, 3-k)]
                assert common
                stats[k, len(common)] += 1
                count += 1
        for f,g in combinations(F, 2):
            assert any(ok(a+b) for a,b in product(arm(p,f,1), arm(p,g,1)))
            pairs += 1
        for f,g,h in permutations(F, 3):
            if g < h:
                assert any(ok(a+b+c) for a,b,c in product(arm(p,f,1),arm(p,g,2),arm(p,h,2)))
                junctions += 1
    print('ordinary triples', pairs, 'three-arm continuations', junctions)
    print('opposite fixed ports', count, sorted(stats.items()), flush=True)


def replay():
    records = iter(json.loads(zlib.decompress((HERE / 'core.json.z').read_bytes())))
    n = Counter()
    def apply(tag, B, p, adapt):
        keys, indices = next(records)
        H = adapt(keys)
        V = sites(B, p)
        S = set(V)
        assert len(S) == len(V) and S.issuperset(H) and len(set(H)) == len(H)
        R = [r for z in V for r in rods(z, p) if S.issuperset(r)]
        for z in H:
            S.remove(z)
        for j in indices:
            assert 0 <= j < len(R)
            a,b,c = R[j]
            x,y,z = (colour(u,p) for u in (a,b,c))
            assert x != y != z
            for u,s,i in ((a,1,x), (c,-1,z)):
                d = E.index(tuple(sorted((i,y))))
                assert step(b,d,s*T[d][y]) == u
                S.remove(u)
            S.remove(b)
        assert not S
        n[tag] += 1
        n['rods'] += len(indices)

    def none(labels):
        assert labels == []
        return ()

    for prism in lengths():
        B = box(prism)
        for p in P:
            apply('prism', B, p, none)
    for w in small:
        for p in P:
            B = box(w)
            k = -len(sites(B,p)) % 3
            if not k:
                apply('central', middle(w), p, none)
            else:
                def attach(labels):
                    j, = labels
                    return beyond(fixed(p,11,k)[j], (-2,) * 6, 11)
                apply('central+arms', central(w), p, attach)
    for i, w, p, k in product(range(6), (2, 3), P, (1, 2)):
        q = p ^ (X[i] if w == 3 else 0)
        def bridge(labels):
            j, l = labels
            x = fixed(p,2*i+1,k)[j]
            y = fixed(q,2*i,3-k)[l]
            return (beyond(x, step((0,) * 6, i, -2), 2*i+1)
                    + beyond(y, step((0,) * 6, i, w), 2*i))
        apply('bridge', strip(i, w), p, bridge)
    assert next(records, 'end') == 'end'
    print('verified', dict(n))
    assert (n['prism'], n['central'], n['central+arms'], n['bridge']) == (1536,472,40,192)


if __name__ == '__main__':
    assert __debug__
    local()
    replay()
    print('PASS: full rectangular boxes and one optional transfer per face')
