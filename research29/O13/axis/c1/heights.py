from labels import *


def divides(X, d, T, G):
    # D R = p^* - q^*, E=(1-X^G)R. Require monic integral Laurent quotient.
    C = Counter()
    E = Counter()
    for i, (a, p, q) in enumerate(T):
        E[-X[i]] += p - q
        E[G - X[i]] -= p - q
        for j, (b, u, v) in enumerate(T):
            C[X[i] - X[j]] += p * u - q * v
    D = {j: x for j, x in C.items() if x}
    lo = min(D)
    hi = max(D)
    while True:
        z = min((j for j in E if E[j]), default=None)
        if z is None:
            return True
        if z - lo > G - d or E[z] % D[lo]:
            return False
        s = E[z] // D[lo]
        for j, x in D.items():
            E[z - lo + j] -= s * x


def scan(T):
    j, (m, b, U), W = T
    z = W[-1][0]
    for a in range(1, 13):
        sets = [
            [x for x in range(1, 23) if (x - a * (y - z)) % 13 == 0]
            for y, p, q in W[:-1]
        ]
        for Z in product(*sets):
            if len(set(Z)) < len(Z) or gcd(*Z) != 1:
                continue
            if not all(x < y for x, y in zip(Z[:m], Z[1:m])) and not all(
                x > y for x, y in zip(Z[:m], Z[1:m])
            ):
                continue
            V = {x: p - q for x, (y, p, q) in zip(Z, W) if p != q}
            if V[min(V)] * V[max(V)] <= 0 or V[min(V)] % V[max(V)]:
                continue
            h = min(V) + max(V)
            if max(Z) >= h or h > 23:
                continue
            for G in range(13, 157, 13):
                if h >= G or 7 * h <= G or h > 11 + G // 13:
                    continue
                yield h, G, Z, divides(Z + (0,), h, W, G)


def fits(U, u):
    x = tuple(abs(a - b) for a, b in zip(u, u[1:]))
    if len(U) == 1:
        return primitive(x) == U[0]
    a, b = U
    for i, j in combinations(range(len(x)), 2):
        t = a[i] * b[j] - a[j] * b[i]
        if not t:
            continue
        s = x[i] * b[j] - x[j] * b[i]
        r = x[j] * a[i] - x[i] * a[j]
        return s * t > 0 and r * t > 0 and add(a, b, s, r) == tuple(v * t for v in x)
    raise ValueError
