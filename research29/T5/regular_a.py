"""Equal tip case of regular_a.md. Homogeneous polynomial signs over open order regions."""
from itertools import product, permutations


class Poly(dict):
    """Degree at most four. Encode the three exponents as decimal digits."""
    def __add__(self, other):
        if not other:
            return self
        result = Poly(self)
        for i, n in other.items():
            result[i] = result.get(i, 0) + n
        return result

    __radd__ = __add__

    def __mul__(self, other):
        if type(other) is int:
            return Poly({i: other * t for i, t in self.items()})
        result = Poly()
        for i, t in self.items():
            for j, w in other.items():
                assert sum(int(v) for v in str(i)) + sum(int(v) for v in str(j)) <= 4
                result[i + j] = result.get(i + j, 0) + t * w
        return result

    __rmul__ = __mul__

    def __sub__(self, other):
        return self + (-1) * other

    def square(self):
        return self * self


PERMS = list(permutations(range(4)))


def act(p, x):
    g = PERMS[p]
    return [x[g.index(i)] for i in range(4)]


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def checks(c, m, s):
    p = [act(i, c) for i in (7, 16)]
    last = act(23, c)
    p.append(act(s, last))
    if s == 8:
        assert act(12, act(8, list(range(4)))) == list(range(4))
        p.append(act(12, last))
    vectors = [[x - y for x, y in zip(z, c)] for z in p]
    total = sum(c)
    for i, x in enumerate(vectors):
        n = dot(x, x)
        yield 'P' + str(i), (2 * total * x[3] + n).square() - 2 * (total + m).square() * n
        for j, y in enumerate(vectors[:i]):
            yield f'A{j}{i}', 4 * dot(x, y).square() - dot(y, y) * n


if __name__ == '__main__':
    count = 0
    for s in (2, 6, 8):
        for order in product(range(3), repeat=3):
            if set(order) != set(range(1 + max(order))):
                continue
            if act(s, list(order) + [-1])[:3] == list(order):
                continue
            x = [Poly({10**i: 1}) for i in range(3)]
            c = [sum(x[:i+1]) for i in order] + [Poly()]
            cuts = [tag for tag, poly in checks(c, x[0], s)
                    if poly and min(poly.values()) < 0 and max(poly.values()) <= 0]
            assert cuts, (s, order)
            print(s, ''.join(map(str, order)), *cuts)
            count += 1
    assert count == 32
    print("PASS", count)
