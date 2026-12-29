from generate import *
from sample import *


def rank(M):
    if not M:
        return 0
    m = [list(r) for r in M]
    for k in range(len(m[0])):
        h = next((r for r in m if r[k]), None)
        if h:
            m.remove(h)
            return 1 + rank(
                [tuple(c * h[k] - x * r[k] for c, x in zip(r, h)) for r in m]
            )
    return 0


if __name__ == "__main__":
    print(Counter((rank(R), len(R)) for R in cones()))
    print(
        Counter(
            (rank(R), len(R))
            for j in range(4)
            for i, R, V in records(open(f"l{j}.out"))
        )
    )
