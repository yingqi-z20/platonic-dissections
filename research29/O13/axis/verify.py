"""Prime-power height labels. Exact integer verification, C++17 helper."""

from collections import Counter
from itertools import combinations
from io import StringIO
from pathlib import Path
from subprocess import run, PIPE
from tempfile import TemporaryDirectory

D = Path(__file__).resolve().parent


def profiles(k, prev=(0, 0)):
    if k == 0:
        yield ()
        return
    for n in range(2, k + 1):
        for p in range(n + 1):
            x = (p, n - p)
            if x < prev:
                continue
            for S in profiles(k - n, x):
                yield (x,) + S


def parts(n):
    if n == 1:
        yield (0,)
        return
    for C in parts(n - 1):
        for z in range(max(C) + 2):
            yield C + (z,)


def weight(u, v):
    return u[0] * v[0] - u[1] * v[1]


def necessary(K, m):
    return sum(v % 2 for v in K) >= m and sum(v > 0 for v in K) >= m


def candidates(k):
    m = (k - 1) // 2
    for S in profiles(k):
        # D reduced modulo the conductor has an odd number of odd coefficients
        # before grouping in k-tuples. At least k coefficients must be odd.
        n = len(S)
        all_pairs = [(i, j, weight(S[i], S[j])) for i, j in combinations(range(n), 2)]
        if sum(v % 2 for i, j, v in all_pairs) < m:
            continue
        assert n * n // 4 < k
        r = sum(p - q for p, q in S)
        if r <= 0 or sum(p * p - q * q for p, q in S) != r:
            continue
        if not necessary([v for i, j, v in all_pairs], m):
            continue
        for C in parts(n):
            K = [v for i, j, v in all_pairs if C[i] == C[j]]
            if sum(K) == r * m and necessary(K, m):
                assert max(C) == 0
                yield S


def verify(exe):
    source = StringIO()
    tables = {}
    for k in (5, 7, 11, 13, 17, 19):
        cases = list(candidates(k))
        print(
            k,
            "tables",
            len(cases),
            "by size",
            dict(sorted(Counter(map(len, cases)).items())),
            flush=True,
        )
        for j, S in enumerate(cases):
            T = tuple(sorted(S, key=lambda v: -sum(abs(weight(v, x)) for x in S)))
            r = sum(p - q for p, q in T)
            assert sum(sum(x) for x in T) == k
            assert len(T) >= 2
            print(k, j, len(T), r, *sum(T, ()), file=source)
            tables[k, j] = T
    output = run(
        [str(exe)], input=source.getvalue(), text=True, stdout=PIPE, check=True
    ).stdout
    lines = iter(output.splitlines())
    found = []
    for (k, j), T in tables.items():
        samples = []
        while True:
            line = next(lines).split()
            if line[0] != "Y":
                break
            Y = tuple(map(int, line[1:]))
            assert len(set(Y)) == len(Y) == len(T)
            W = [0] * k
            for i, x in enumerate(T):
                for l, y in enumerate(T):
                    W[(Y[i] - Y[l]) % k] += weight(x, y)
            assert len(set(W)) == 1 and W[0] > 0
            samples.append(Y)
        a, b, n, c, nodes = map(int, line)
        assert (k, j, len(T)) == (a, b, n) and nodes > 0
        assert len(samples) == min(4, c)
        if c:
            found.append((k, T, c))
            print("possible", k, "profile", T, "labels", c, "sample", samples[0])
    assert next(lines, None) is None
    assert found == [(19, ((2, 0),) * 3 + ((1, 2),) * 3 + ((1, 1),) * 2, 72)]
    print("prime labels check OK")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    with TemporaryDirectory(dir=D) as tmp:
        exe = Path(tmp) / "mark"
        run(
            ["c++", "-std=c++17", "-O3", str(D / "mark.cpp"), "-o", str(exe)],
            check=True,
        )
        verify(exe)
