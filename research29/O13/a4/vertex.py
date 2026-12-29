from faces import *

directions = [-3, -2, -1, 1, 2, 3]


@cache
def columns6(A):
    U = amask(A)
    V = []
    for f in directions:
        val = Counter(ev(g, f) for g in U)
        V.append(tuple(val[y] - val[3] for y in directions[:-1]))
    return V


@lru_cache(maxsize=400000)
def det6(V):
    if not V:
        return 1
    return sum(
        ((-1) ** j) * w[-1] * det6(tuple(v[:-1] for i, v in enumerate(V) if i != j))
        for j, w in enumerate(V)
        if w[-1]
    )


def exp6(J, t):
    V = [0] * 6
    for j, a in zip(J, t):
        if a:
            k = directions[j]
            V[3 * (a - 1) + abs(k) - 1] += 1 if k > 0 else -1
    return tuple(V)


def coeff6(S):
    X = [columns6(A) for A in S]
    for J in combinations(range(6), 5):
        K = Counter()
        for t in product(range(3), repeat=5):
            u = det6(tuple(X[i][j] for i, j in zip(t, J)))
            if u:
                K[exp6(J, t)] += u
        yield [(k, w) for k, w in K.items() if w]


if __name__ == "__main__":
    L = list(load(open("inventory.txt")))
    seen = set()
    with open("six.in", "w") as out:
        for h in open("face.out"):
            j = int(h.split()[0])
            if j in seen:
                continue
            seen.add(j)
            _, s, S, d = L[j]
            P = list(coeff6(S))
            print(j, len(P), file=out)
            for Z in P:
                print(len(Z), *(a for u, c in Z for a in (c,) + u), file=out)
    print(len(seen), det6.cache_info())
