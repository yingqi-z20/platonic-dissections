"""Check which triples can contribute to a single ordinary apex orbit."""

from geometry import *
from profiles import degrees


def classes(n):
    return sorted({tuple(sorted({ev(g, 1) for g in c})) for c in cosets(n)})


def check(sizes):
    options = []
    for x in degrees(sizes):
        if max(x) > 8:
            continue
        for orbits in product(*(classes(n) for n in sizes)):
            if all(
                sum(n * a // len(U) for n, a, U in zip(sizes, x, orbits) if j in U) == 8
                for j in (-3, -2, -1, 1, 2, 3)
            ):
                options.append(
                    (x, tuple(len(U) if a else 0 for a, U in zip(x, orbits)))
                )
    return sorted(set(options))


if __name__ == "__main__":
    for n in [
        (8, 3, 2),
        (6, 4, 3),
        (12, 3, 2),
        (8, 6, 3),
        (8, 8, 3),
        (12, 4, 3),
        (16, 2, 1),
    ]:
        print(n, check(n))
