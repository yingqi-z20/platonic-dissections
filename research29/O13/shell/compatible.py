from sizes import *


def pairs(X):
    return frozenset(P[g][I[h]] for g in X for h in X if g != h)


def avail(U):
    return frozenset(h for h in H if h and h not in U)


def maximal(U):
    return {x for x in U if not any(x < y for y in U)}


def sets(n):
    return {pairs([0, *X]) for X in combinations(H[1:], n - 1)}


def domains(a):
    B = profiles(a)
    cliques = {X: pairs(X) for v, Z in B.items() for X in Z}
    for L in maximal({avail(X) for X in sets((sum(a) + 5) // 6)}):
        C = {V: W for V, Z in B.items() if (W := [X for X in Z if cliques[X] <= L])}
        if adj(C, 12):
            yield L, C


if __name__ == "__main__":
    print("D", maximal({avail(X) for X in sets(3)}))
    for k in range(2, 5):
        print("cliques", k, len(sets(k)))
    for a in types():
        W = list(domains(a))
        print("".join(map(str, a)), len(W), sorted(len(A) for L, A in W), flush=True)
