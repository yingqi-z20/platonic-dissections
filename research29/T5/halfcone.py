"""T5. Check the exceptional half-corner by finite S4 packings."""
from itertools import permutations, product


G = list(permutations(range(4)))
INVERSE = [tuple(s.index(i) for i in range(4)) for s in G]
COMPOSE = [[G.index(tuple(s[i] for i in r)) for r in G] for s in G]
CASES = ((6, 13), (6, 16), (7, 12), (7, 16), (7, 17), (8, 13), (9, 17), (11, 15))


def act(h, z):
    return tuple(z[i] for i in INVERSE[h])


def packings(p, q, z, cut):
    """Only cover the compulsory rows. The identity tile is compulsory."""
    k = z[1:].index(0) + 1
    rows = set()
    tiles = {}
    for h in range(24):
        y = act(h, z)
        if y[3] <= z[0]:
            rows.add(h)
        if y[0] <= z[0] and y != z:
            continue
        if cut >= 1 and y[k] == max(z):
            continue
        if cut >= 2 and y == z and G[h][0] == k:
            continue
        tiles[h] = {h, COMPOSE[p][h], COMPOSE[q][h]}

    def extend(open_rows, used):
        if not open_rows:
            return True
        i = min(open_rows)
        for t in tiles.values():
            if i in t and t.isdisjoint(used) and extend(open_rows - t, used | t):
                return True
        return False

    assert 0 in tiles
    return extend(rows - tiles[0], tiles[0])


if __name__ == '__main__':
    orders = [z for z in product(range(4), repeat=4)
              if z[1:].count(0) == 1 and set(z) == set(range(1 + max(z)))]
    print("orders", len(orders))
    for p, q in CASES:
        assert G[p][0] == 1 and G[q][0] == 2
        survive = [[z for z in orders if packings(p, q, z, k)] for k in range(3)]
        print(p, q, *map(len, survive), "before last", *survive[1])
        assert not survive[2]
    print("PASS")
