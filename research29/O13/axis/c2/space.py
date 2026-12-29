from collections import Counter
from math import gcd
from itertools import product
from modp import jobs


def initial(T, V):
    n = len(T)
    F = [k for k, (a, b) in enumerate(V) if (a - b) % 3]
    J = [k for k, (a, b) in enumerate(V) if (a + b) % 3]
    U = [k for k, (_, p, q) in enumerate(T) if p != q]
    for i, j in product(F, repeat=2):
        if (i == j) != (len(F) == 1):
            continue
        if i in U and set(U) <= set(F):
            continue
        for k in J:
            if k not in F and k and (T[i][0] + T[j][0] - T[k][0]) % 13 == 0:
                order = (
                    [(0, h) for h in range(1, n)]
                    + [(i, h) for h in F if h != i]
                    + [(h, j) for h in F if h != j]
                    + [(h, k) for h in J if h != k]
                    + [(j, k)]
                )
                opts = []
                for x, y in product(U, repeat=2):
                    if (x == y) != (len(U) == 1):
                        continue
                    p, q = T[x][1:]
                    a, b = T[y][1:]
                    if (p - q) * (a - b) <= 0 or (p - q) % (a - b):
                        continue
                    if a + b == 1 and all(a1 != b1 for _, a1, b1 in T[1:]):
                        continue
                    if i in U and y in F:
                        continue
                    opts.append(
                        (
                            x,
                            y,
                            [(x, h) for h in U if h != x]
                            + [(h, y) for h in U if h != y],
                        )
                    )
                if opts:
                    yield (i, j, k), order, opts


def sub(x, y):
    return tuple(a - b for a, b in zip(x, y))


def negative(x):
    return tuple(-a for a in x)


def unit(x):
    g = gcd(*x)
    if not g:
        return x
    return tuple(z // g for z in x)


def project(A, z):
    j = next(i for i, x in enumerate(z) if x)
    u = z[j]
    s = 1 if u > 0 else -1
    return tuple(
        zip(
            *(
                unit(tuple(s * (u * b[h] - z[h] * b[j]) for b in A))
                for h in range(len(z))
                if h != j
            )
        )
    )


def feasible(V):
    while V:
        if any(max(v) <= 0 for v in V):
            return False
        if len(next(iter(V))) == 1:
            return True
        j = min(
            range(len(next(iter(V)))),
            key=lambda j: sum(x[j] > 0 for x in V) * sum(x[j] < 0 for x in V),
        )
        P = [x for x in V if x[j] > 0]
        N = [x for x in V if x[j] < 0]
        W = {x[:j] + x[j + 1 :] for x in V if x[j] == 0}
        for x in P:
            for y in N:
                W.add(
                    unit(
                        tuple(
                            a * y[j] * (-1) + b * x[j]
                            for k, (a, b) in enumerate(zip(x, y))
                            if k != j
                        )
                    )
                )
        V = W
    return True


# original basis free variables always correspond to physical heights.
def choices(T, V):
    n = len(V)
    A = tuple(tuple(int(k == j) for j in range(1, n)) for k in range(n))
    buckets = [[] for _ in range(7)]
    L = [x for x, p, q in T]
    for j, (a, b) in enumerate(V):
        for k, (c, d) in enumerate(V[:j]):
            w = (a * c - b * d) % 3
            if not w:
                continue
            r = (L[j] - L[k]) % 13
            buckets[min(r, 13 - r)].append((j, k, w) if r <= 6 else (k, j, w))

    def rec(B):
        global calls
        calls += 1
        if B in seen:
            return
        seen.add(B)
        if not B or len(set(B)) != n:
            return
        H = {unit(sub(B[y], B[x])) for x, y in order}
        if any(max(x) <= 0 or negative(x) in H for x in H):
            return
        best = None
        for r, edges in enumerate(buckets):
            if not edges:
                continue
            M = Counter()
            for j, k, w in edges:
                x = sub(B[j], B[k])
                if r == 0:
                    x = max(x, negative(x))
                M[x] += w
            F = [x for x, w in M.items() if w % 3]
            if not F:
                continue
            if len(F) == 1:
                return
            v = F[0]
            opts = set()
            for u in F[1:]:
                for y in [u, negative(u)] if not r else [u]:
                    z = unit(sub(v, y))
                    z = max(z, negative(z))
                    if min(z) < 0 and z not in H and negative(z) not in H:
                        opts.add(z)
            if not opts:
                return
            if best == None or len(opts) < len(best):
                best = opts
        if best is None:
            for x, y, more in limits:
                G = H | {unit(sub(B[h], B[j])) for j, h in more}
                G |= {
                    unit(tuple(a + b - c for a, b, c in zip(B[x], B[y], v))) for v in B
                }
                if feasible(G):
                    yield B, x, y
        elif len(B[0]) > 1:
            for z in best:
                yield from rec(project(B, z))

    for (i, j, k), order, limits in initial(T, V):
        seen = set()
        z = tuple(a + b - c for a, b, c in zip(A[i], A[j], A[k]))
        yield from rec(project(A, z))


calls = 0


def write(src, sg, out):
    global calls
    calls = 0
    n = 0
    for num, (i, m, T, V) in enumerate(jobs(src, sg)):
        for B, x, y in choices(T, V):
            assert len(B[0]) == 1
            print(num, x, y, len(B[0]), *sum(B, ()), file=out)
            n += 1
    print("subspace visits, feasible rays", calls, n, flush=True)
