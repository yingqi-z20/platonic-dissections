"""Discrete verifications of the digital aperture lemma (small examples)."""

from itertools import product, accumulate
from math import prod


def digitsets(M):
    P = [1] + [2 * x for x in M]
    A = [[0]]
    for m in M:
        A.append(A[-1] + [a + m for a in A[-1]])
    B = [[0] for i in P]
    for j in reversed(range(1, len(M))):
        B[j] = [q + t for t in B[j + 1] for q in range(0, M[j], P[j])]
    return P, A, B


def moves(M, h):
    r = len(M)
    P, A, B = digitsets(M)
    for j in reversed(range(1, r + 1)):
        adds = 0
        for theta in range(M[j - 1]):
            choices = []
            s = 0
            for i in range(1, j + 1):
                yi = theta % P[i]
                t = yi % M[i - 1]
                bit = int(yi >= M[i - 1])
                if not (0 <= t + (bit * M[i - 1]) - s < M[i - 1]) and not (
                    0 <= t + (bit * M[i - 1]) - s - h[i - 1] < M[i - 1]
                ):
                    break
                assert s + h[i - 1] < M[i - 1]
                if t < s or t >= s + h[i - 1]:
                    choices.append((0, 1))
                elif bit == 0:
                    choices.append((-1, 0))
                else:
                    choices.append((1, 2))
                    s += h[i - 1]
            else:
                choices += [(0, 1)] * (r - j)
                yield j, theta, choices


def test(M, h, physical):
    r = len(M)
    P, A, B = digitsets(M)
    assert all(m % pp == hh % pp == 0 and 0 <= 2 * hh < m for m, hh, pp in zip(M, h, P))
    assert all(f < m for f, m in zip(accumulate(h), M))
    p = P[-1]
    C = B[1]
    assert sorted(t + u for t in A[-1] for u in C) == list(range(p))

    def val(a, b):
        return sum(x * y for x, y in zip(a, b))

    X = {val(a, M): a for a in product(range(-1, 3), repeat=r)}
    assert len(X) == 4**r
    f = {x: val(a, h) for x, a in X.items()}
    S = {x: {(n + t) % p for t in C} for x, n in f.items()}
    time = p * 2
    rows = {x: set() for x in X}
    count = 0
    for j, u, box in moves(M, h):
        count += 1
        theta = u + sum(M[j:])
        col = sorted(val(a, M) for a in product(*box))
        assert col == [col[0] + v for v in A[-1]]
        plus = {(theta + M[j - 1] + v) % p for v in B[j]}
        minus = {(theta + v) % p for v in B[j]}
        assert len(plus) == len(minus) == len(B[j]) and not plus & minus
        for x in col:
            assert minus <= S[x] and not plus & S[x]
            S[x] = (S[x] - minus) | plus
            if physical:
                for v in A[j - 1]:
                    y = time + theta + v
                    assert y not in rows[x]
                    rows[x].add(y)
        time += 2 * p
    assert all(S[x] == {(t + sum(M)) % p for t in C} for x in A[-1])
    if physical:
        stop = time + 2 * p + sum(M)
        for x, n in f.items():
            U = rows[x]
            for t in range(n, stop):
                if t not in U:
                    for v in A[-1]:
                        assert v + t not in U
                        U.add(v + t)
            if x in A[-1]:
                assert max(U) < stop
            for i in range(stop, stop + 2 * p):
                if i not in U:
                    assert i % p in S[x]
                    for v in A[-1]:
                        assert v + i not in U
                        U.add(v + i)
                else:
                    assert i % p not in S[x]
    return count


def main():
    assert __debug__
    for M, h, phys in [
        ([1, 6, 36], [0, 2, 12], True),
        ([1, 8, 48], [0, 2, 16], True),
        ([1, 6, 36, 216], [0, 2, 12, 72], False),
        ([1, 8, 64, 512, 4096], [0, 2, 16, 128, 1024], False),
    ]:
        print(M, h, test(M, h, phys), "moves,", "full rods" if phys else "origin state")


if __name__ == "__main__":
    main()
