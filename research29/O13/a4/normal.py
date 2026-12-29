from high import *


def tables(src, ac, inventory):
    U = {}
    for i, V in basis(src):
        if len(V) <= 2:
            continue
        _, s, T, D = inventory[i]
        assert s == (6, 4, 3)
        X, Y, Z = map(amask, T)
        for h in range(48):
            g = I[h]
            A, B, C = (left(h, right(w, g)) for w in (X, Y, Z))
            assert all(set(T) <= set(H) for T in (A, B, C))
            if ac == 4:
                if len({ev(g, 1) for g in A}) != 6:
                    continue
            else:
                if "1,0" not in D:
                    continue
                if any(
                    sum(ev(g, 1) == u for g in A) + 2 * sum(ev(g, ac) == u for g in C)
                    != 2
                    for u in axes
                ):
                    continue
            T1 = min(tuple(bits(left(k, L)) for L in (A, B, C)) for k in H)
            U[T1] = i
    return sorted(U)


def emit_table(f, T, ac):
    print("t", ac, len(T), 1, file=f)
    for s in T:
        print(*s, file=f)
    print(1, 0, 0, 0, -5, 3, 2, -6, 2, -2, file=f)


if __name__ == "__main__":
    T = list(load(open("inventory.txt")))
    for ac in [4, -1, 2]:
        W = tables(open("vertex.out"), ac, T)
        print(ac, len(W))
        with open(f"t{ac}.in", "w") as f:
            emit_table(f, W, ac)
