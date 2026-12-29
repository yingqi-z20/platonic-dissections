from pairs import parse, D, sys
from itertools import combinations, product
from pysat.solvers import Solver

sys.path.insert(0, str(D.parent / "certificate"))
from geometry import G, I, P

H = [h for h, g in enumerate(G) if g[0] * g[1] * g[2] > 0]
assert len(H) == 24 and sum(1 << h for h in H) == 115901460998505


def maps(h, x):
    return tuple((1 if a > 0 else -1) * x[abs(a) - 1] for a in G[I[h]])


def encode(S, t, d, sign):
    delta = [[maps(I[h], w) for w in t] for h in range(48)]

    def inside(u):
        a, b, c = u
        return a + abs(b) + abs(c) <= 0 and (not sign or a + b + c < 0)

    def add(u, v, s=1):
        return tuple(a + s * b for a, b in zip(u, v, strict=True))

    R = [
        (-i, b, c)
        for i in range(d + 1)
        for b, c in product(range(-i, i + 1), repeat=2)
        if inside((-i, b, c))
    ]
    keys = {}
    clauses = []
    for q in R:
        bins = {h: [] for h in H}
        for i, w in enumerate(S):
            for h in H:
                b = add(q, delta[h][i], -1)
                if not all(inside(add(b, r)) for r in delta[h]):
                    continue
                v = keys.setdefault((h, b), len(keys) + 1)
                for g in w:
                    bins[P[g][h]].append(v)
        for a in set(tuple(v) for v in bins.values()):
            clauses.append(list(a))
            for i, j in combinations(a, 2):
                clauses.append([-i, -j])
    return len(R), len(keys), clauses


def prove(tmp):
    tab = (tmp.parent / "d1a.in").read_text().splitlines()
    for i, r, ids in parse((tmp / "pair.out").read_text()):
        assert r == [(1, 0, 0, 0, 0, 0, 0, 1, 0)]
        t = [r[0][3 * j : 3 * j + 3] for j in range(3)]
        for k in ids:
            S = [[g for g in H if w >> g & 1] for w in map(int, tab[k].split())]
            assert list(map(len, S)) == [6, 4, 3]
            solved = False
            for d, sign in [
                (2, 0),
                (3, 0),
                (4, 0),
                (4, 1),
                (5, 0),
                (5, 1),
                (6, 0),
                (6, 1),
            ]:
                n, m, f = encode(S, t, d, sign)
                result = []
                for backend in ["cadical195", "glucose4"]:
                    with Solver(name=backend, bootstrap_with=f) as h:
                        h.conf_budget(200000)
                        result.append(h.solve_limited())
                print(k, d, sign, n, m, len(f), result, flush=True)
                if result == [False, False]:
                    solved = True
                    break
            assert solved


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError
    prove(D / "q1")
