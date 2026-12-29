"""Check the integer coefficient identities used in README.md on small boards."""
from collections import Counter
from itertools import product


def weight_table(n, tetra, s):
    total = n - 1 if tetra else 2 * n - s
    data = Counter()
    for a, b, c in product(range(n), repeat=3):
        d = total - a - b - c
        if 0 <= d < n:
            data[c - d] += 1
    return data


def denominator(data):
    out = Counter()
    for j, v in data.items():
        out[j] += 2*v
        out[j+1] -= v
        out[j-1] -= v
    return out


def folded(data, k):
    out = [0] * k
    for j, v in data.items():
        out[j % k] += v
    return out


def check(n):
    t = weight_table(n, True, 1)
    a = weight_table(n, False, 1)
    b = weight_table(n, False, 2)
    rhs = Counter({0: n + 1})
    rhs.subtract(range(-n, n+1, 2))
    assert denominator(t) == rhs
    a.subtract(b)
    assert a == Counter({2*j-n+1: -1 for j in range(n)})
    # The last identity is evaluated in Z[u]/(1+u^2+...+u^(k-2))
    # for even k, and Z[u]/(1+u+...+u^(k-1)) for odd k.
    raw = Counter()
    for j, v in b.items():
        raw[j+n-1] += v
        raw[j+n] -= 2*v
        raw[j+n+1] += v
    raw[0] -= 2*n
    for k in range(3, 2*n+1):
        if 2*n % k == 0:
            values = folded(raw, k)
            assert values == (values[2:] + values[:2])


if __name__ == "__main__":
    for n in range(1, 51):
        check(n)
    print("OK  N=1..50, T and O, integer coefficient checks")
