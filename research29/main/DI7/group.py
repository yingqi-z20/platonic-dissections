"""The common 120-element group on the three special direction orbits."""
from pathlib import Path
from itertools import combinations, permutations, product
from collections import Counter, defaultdict
from functools import lru_cache
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "golden"))
from verify import I, D, axes, roots, reflect, neg, cyc, dot, cross, p, zero, one

def sortedv(vectors):
    return sorted(vectors, key=lambda x: tuple(a for z in x for a in (z.a, z.b)))

X = sortedv(I) + sortedv(D) + sortedv(roots | axes)
L = (range(12), range(12, 32), range(32, 62))
ind = {x: i for i, x in enumerate(X)}

def prod(g, h):
    return tuple(g[i] for i in h)

def inv(g):
    return tuple(g.index(i) for i in range(len(g)))

def group():
    flip = lambda v: (-v[0], v[1], v[2])
    generators = [tuple(ind[f(v)] for v in X) for f in (flip, cyc, reflect)]
    result = [tuple(range(len(X)))]
    for g in result:
        for h in generators:
            if (k := prod(g, h)) not in result:
                result.append(k)
    assert len(result) == 120
    return sorted(result)

G = group()
P = [[G.index(prod(g, h)) for h in G] for g in G]
J = [r.index(0) for r in P]
assert all(P[u][0] == P[0][u] == u and P[J[u]][u] == 0 for u in range(120))
assert G[-1] == tuple(ind[neg(x)] for x in X)
for v in L:
    assert set(v) == {g[v[0]] for g in G}
    assert [G[-1][i] for i in v] == list(reversed(v))
