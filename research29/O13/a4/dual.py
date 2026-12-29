from normal import *
from collections import Counter

sys.path.insert(0, str(root.parent / "double"))
from forms import opposite, adjacent, allowed


@cache
def pairs(B):
    U = amask(B)
    combo = []
    assert P[0][0] == 0 and G[0] == (1, 2, 3)
    for a, b in combinations(H, 2):
        if not a:
            continue
        if (B | bits(right(U, a)) | bits(right(U, b))) == bits(H):
            combo.append((1 << a) | (1 << b))
    assert combo
    return combo


def dual(Q, c):
    covers = [pairs(B) for A, B, C in Q]
    known = {}
    for R in opposite() if c == -1 else adjacent():
        v, w = allowed(R, c)
        k = (v & bits(H), w & bits(H))
        if k not in known:
            known[k] = [
                i
                for i, T in enumerate(covers)
                if all(any(p & u == p for p in T) for u in k)
            ]
        for i in known[k]:
            yield i, 1, c, R


def prepare(T, c, src, path):
    Q = tables(src, c, T)
    with open(path / f"in{c}.txt", "w") as f:
        for q in Q:
            print(6, 4, 3, *q, file=f)
    Z = list(dual(Q, c))
    print(c, len(Q), len(Z), Counter(len(R) for i, a, c, R in Z), flush=True)
    show(Z, open(path / f"dual{c}.in", "w"))
    return Z


if __name__ == "__main__":
    T = list(load(open("inventory.txt")))
    for c in [-1, 2]:
        prepare(T, c, open("vertex.out"), root)
