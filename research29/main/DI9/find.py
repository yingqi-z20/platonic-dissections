"""Optional regeneration with python-sat. No SAT solver is used in check.py."""
from model import *
from pysat.solvers import Solver
import zlib
import json


def solve(B, p, variants):
    V = sites(B, p)
    assert len(V) == len(set(V))
    W = set(V)
    R = [r for z in V for r in rods(z, p) if W.issuperset(r)]
    for budget in [25000, 500000, 10000000]:
        for labels, holes in variants:
            free = W.difference(holes)
            if len(free) % 3 or len(free) != len(W)-len(holes):
                continue
            by = {z: [] for z in V if z in free}
            with Solver(name="cadical195") as s:
                nums = [None]
                for j, t in enumerate(R):
                    if free.issuperset(t):
                        for u in t:
                            by[u].append(len(nums))
                        nums.append(j)
                for r in by.values():
                    s.add_clause(r)
                    for a, b in combinations(r, 2):
                        s.add_clause([-a, -b])
                s.conf_budget(budget)
                if s.solve_limited():
                    return [labels, [nums[i] for i in s.get_model() if i > 0]]
    raise RuntimeError((len(V), p, len(variants)))


def records():
    for L0 in lengths():
        B = box(L0)
        for p in P:
            yield solve(B, p, [([], ())])
    print('prisms done', flush=True)
    for w in small:
        for p in P:
            B = box(w)
            k = -len(sites(B, p)) % 3
            if not k:
                yield solve(middle(w), p, [([], ())])
            else:
                opts = [([j], beyond(x, (-2,) * 6, 11)) for j,x in enumerate(fixed(p, 11, k))]
                yield solve(central(w), p, opts)
    print('central blocks done', flush=True)
    for i, w, p, k in product(range(6), (2, 3), P, (1, 2)):
        q = p ^ (X[i] if w == 3 else 0)
        U, V = fixed(p, 2*i+1, k), fixed(q, 2*i, 3-k)
        opts = []
        for j, x in enumerate(U):
            for l, y in enumerate(V):
                a = beyond(x, step((0,) * 6, i, -2), 2*i+1)
                b = beyond(y, step((0,) * 6, i, w), 2*i)
                opts.append(([j, l], a+b))
        yield solve(strip(i, w), p, opts)
    print('bridges done', flush=True)


if __name__ == '__main__':
    out = []
    for r in records():
        out.append(r)
        if len(out) % 128 == 0:
            print(len(out), flush=True)
    path = HERE / 'core.json.z'
    path.write_bytes(zlib.compress(json.dumps(out, separators=(',', ':')).encode(), 9))
    print(len(out), path.stat().st_size)
