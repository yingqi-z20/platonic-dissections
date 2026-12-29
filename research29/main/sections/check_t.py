"""Ranks of the 253 normalized triples of tetrahedron symmetries."""
from collections import Counter
from itertools import combinations, permutations


def det(m):
    if not m:
        return 1
    return sum((-1)**j * a * det([row[:j]+row[j+1:] for row in m[1:]])
               for j, a in enumerate(m[0]) if a)


def rank(a):
    for k in range(min(len(a), len(a[0])), 0, -1):
        for rows in combinations(a, k):
            for cols in combinations(range(len(a[0])), k):
                if det([[row[j] for j in cols] for row in rows]):
                    return k
    return 0


def check():
    p = list(permutations(range(4)))
    counts = Counter()
    for g, h in combinations(p[1:], 2):
        a = [[sum(u[j] == i for u in (p[0], g, h)) for j in range(4)]
             for i in range(4)]
        r = rank(a)
        forced = [j for j in range(4)
                  if rank([row[:j]+row[j+1:] for row in a]) < r]
        if not forced:
            raise AssertionError((g, h))
        counts[r, len(forced)] += 1
    if counts != {(4, 4): 177, (3, 2): 36, (3, 1): 36, (2, 1): 4}:
        raise AssertionError(counts)
    print("OK", sum(counts.values()), "triples", dict(counts))


if __name__ == "__main__":
    check()
