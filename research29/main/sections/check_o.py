"""Integer-only check for the octahedral three-orientation problem."""
from collections import Counter
from itertools import combinations, permutations, product


def rank(rows):
    a = [list(row) for row in rows]
    r = 0
    for j in range(len(a[0])):
        pivot = next((i for i in range(r, len(a)) if a[i][j]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        for i in range(r+1, len(a)):
            if a[i][j]:
                p, q = a[r][j], a[i][j]
                a[i] = [p*x - q*y for x, y in zip(a[i], a[r])]
        r += 1
    return r


def check():
    # The eight outward directions are indexed by a sign and one of four axes.
    group = list(product(permutations(range(4)), (1, -1)))
    axes = list(product(range(4), (1, -1)))
    counts = Counter()
    for a, b in combinations(group[1:], 2):
        maps = (group[0], a, b)
        rows = [[sum((p[j], e*sign) == u for p, e in maps)
                 for j, sign in axes] for u in axes]
        r = rank(rows)
        pinned = {j for i, (j, _) in enumerate(axes)
                  if rank([row[:i]+row[i+1:] for row in rows]) < r}
        candidates = [k for k in range(4)
                      if all(p.index(k) in pinned for p, e in maps)]
        if not candidates:
            raise AssertionError((maps, rows))
        counts[len(candidates)] += 1
    print("OK", sum(counts.values()), "triples, common output coordinates", dict(counts))
    return counts


if __name__ == "__main__":
    check()
