"""Cyclic group, Y=fA. Integer tests for densities in [0,1], not Boolean.
See cycle_a.md. All coordinates are ranked from smallest to largest.
"""
from itertools import product
from regular_a import Poly, PERMS, act, dot

G = (0, 7, 17, 22)
H = tuple(i for i, p in enumerate(PERMS) if p[3] == 3)
D = tuple(i for i in range(24) if i not in H)
op = [[PERMS.index(tuple(p[k] for k in q)) for q in PERMS] for p in PERMS]
inv = [p.index(0) for p in op]
column = {op[k][h]: h for k in G for h in H}
assert len(column) == 24 and len(H) == 6


def negative(p):
    return min(p.values(), default=0) < 0 and max(p.values()) <= 0


def forbidden(order, matched, t):
    """A pair of positive entries of J (or R in the matched case)."""
    x = [Poly({10**i: 1}) for i in range(3)]
    c = [sum(x[:i+1]) for i in order] + [Poly()]
    total = sum(c)
    v = {i: [a-b for a, b in zip(act(i, c), c)] for i in D}
    n = {i: dot(r, r) for i, r in v.items()}
    bad = set()
    for i in D:
        if matched:
            p = (2*total*v[i][3] + n[i]).square() - 2*(total+x[0]).square()*n[i]
            if negative(p):
                bad.add((i, i))
        for j in D:
            z = dot(v[i], v[j])
            if negative(z) or negative(4*z.square()-n[i]*n[j]):
                bad.add((i, j))
    # A direction exactly e3 - e_i, up to a positive scalar.
    ranks = list(order) + [-1]
    ray = {}
    for i in D:
        y = act(i, ranks)
        if sum(a != b for a, b in zip(y, ranks)) == 2:
            ray[i] = PERMS[i][3]
    for i in ray:
        for j in ray:
            if ray[i] != ray[j]:
                bad.add((i, j))
    images = {i: (i, op[t][i], op[inv[t]][i]) for i in D}
    return {(i, j) for i in D for j in D
            if any((a, b) in bad for a in images[i] for b in images[j])}


def check(order, L, s, t, bad):
    # t=0 iff B'=C. If sC != C then R and J use one cone.
    matched = t == 0
    common = matched and act(s, list(order)+[-1])[:3] != list(order)
    z = [int(column[i] in L) for i in range(24)]
    lo = [0]*48
    hi = [int(i in D and not z[i]) for i in range(24)] + [1]*24
    for h in H:
        lo[24+h] = hi[24+h] = int(h in L)
    eq = [([24+i, op[inv[s]][i]], [i], z[i]) for i in D]
    eq += [([op[k][h] for k in G], [], 1-z[h]) for h in H]
    pairs = set()
    for i, j in bad:
        pairs.add((24+i, 24+j))
        if matched:
            pairs.add((i, j))
        if common:
            pairs.add((i, 24+j))
    pairs = sorted({tuple(sorted(pair)) for pair in pairs})
    for i, j in pairs:
        if i == j:
            hi[i] = 0
    counts = [0, 0, 0]

    def visit(lower, upper):
        if any(a > b for a, b in zip(lower, upper)):
            counts[0] += 1
            return
        while True:
            changed = False
            for a, b, d in eq:
                low = sum(lower[i] for i in a) - sum(upper[i] for i in b)
                high = sum(upper[i] for i in a) - sum(lower[i] for i in b)
                if low > d or high < d:
                    counts[0] += 1
                    return
                if low == high:
                    continue
                if low == d or high == d:
                    changed = True
                    for i in a+b:
                        if (i in a) == (low == d):
                            upper[i] = lower[i]
                        else:
                            lower[i] = upper[i]
            if not changed:
                break
        # When C0=C1 but C2 differs, all three returns imply an
        # impossible regular tetrahedron. Used only for J.
        if order[0] == order[1] != order[2] and all(lower[24+k] for k in G):
            counts[1] += 1
            return
        for i, j in pairs:
            if upper[i] and upper[j]:
                counts[2] += 1
                for k in (i, j):
                    new = upper.copy()
                    new[k] = 0
                    visit(lower.copy(), new)
                return
        raise AssertionError((order, L, s, t, lower, upper))

    visit(lo, hi)
    return counts


def scenarios():
    for order in product(range(3), repeat=3):
        if set(order) != set(range(max(order)+1)):
            continue
        c = list(order)+[-1]
        stabilizer = [i for i in H if act(i, c) == c]
        for s in (2, 6, 8):
            yield order, stabilizer, s, 0
            for t in stabilizer[1:]:
                if (s == inv[s]) != (t == inv[t]):
                    continue
                for take in product((0, 1), repeat=len(stabilizer)-1):
                    L = [0]+[h for h, b in zip(stabilizer[1:], take) if b]
                    if all(op[t][h] in L for h in L):
                        yield order, L, s, t


if __name__ == '__main__':
    cache = {}
    totals = [[0]*4, [0]*4]
    for order, L, s, t in scenarios():
        key = (order, t)
        if key not in cache:
            cache[key] = forbidden(order, t == 0, t)
        counts = check(order, L, s, t, cache[key])
        assert counts[0]+counts[1] == 1+counts[2]
        print(''.join(map(str, order)), s, t, ','.join(map(str, L)), *counts)
        totals[t != 0] = [a+b for a, b in zip(totals[t != 0], [1]+counts)]
    print('PASS', *totals)
