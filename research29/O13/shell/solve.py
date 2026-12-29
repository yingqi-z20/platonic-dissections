from bounds import *

sys.path.insert(0, str(D.parent / "inverse"))
from design import Find


def allowed(a):
    return sorted({X for L, C in domains(a) for V, Z in filtered(C).items() for X in Z})


def test(a, backend, cap=50000, depth=3):
    U = allowed(a)
    if not U:
        return 0, False
    B = tuple(x for x, z in zip(E, a) if z)
    F = Find(H, tuple(z for z in a if z), backend)
    V = tuple(lin(x, E[0], -1) for x in B)
    F.board(V, 0, 0)
    Z = []
    for X in U:
        p = F.var()
        Z.append(p)
        for h in H:
            if not a[T[h][0]]:
                continue
            x = F.pre[0, lin(E[1], act(I[h], E[0])), h]
            assert x > 0
            F.emit(-p, x if h in X else -x)
    F.emit(*Z)
    for d in range(1, depth + 1):
        F.board(V, d)
        z = F.solve(cap)
        print(
            "".join(map(str, a)),
            len(U),
            d,
            F.n,
            F.s.accum_stats()["conflicts"],
            z,
            *(F.get() if z else ()),
            flush=True,
        )
        if z is False:
            break
    F.s.delete()
    return len(U), z


if __name__ == "__main__":
    t = monotonic()
    count = 0
    pending = []
    for a in types(m=0):
        if sum(z > 0 for z in a) != int(sys.argv[2] if len(sys.argv) > 2 else 6):
            continue
        n, x = test(a, sys.argv[1] if len(sys.argv) > 1 else "cadical195")
        count += n
        if x is not False:
            pending.append(a)
    print("count", count, "pending", pending, "seconds", monotonic() - t)
