from pathlib import Path
import sys

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "odd"))
from raycheck import *
from io import StringIO


def perms(V, B, d, e, t):
    T = triples(V)
    n = len(B)
    order = guards(V, d, e, tuple(map(int, t)), None, None)
    seen = set()

    def rec(Y):
        if Y in seen:
            return
        seen.add(Y)
        if len(set(Y)) != n:
            return
        R = {unit(sub(add(Y[i], Y[l]), Y[j])) for i, j, l in order}
        if not feasible(R):
            return
        W = [set() for i in range(13)]
        label = {}
        for i, j, k, r, _ in T:
            v = sub(add(Y[i], Y[j]), Y[k])
            if label.setdefault(v, r) != r:
                return
            W[r].add(v)
        yield Y
        if len(Y[0]) == 1:
            return
        done = set()
        for S in W:
            for a, b in product(S, repeat=2):
                if a <= b:
                    continue
                f = direction(sub(a, b))
                if min(f) >= 0 or f in done or f in R or negative(f) in R:
                    continue
                done.add(f)
                yield from rec(project(Y, f))

    yield from rec(tuple(B))


def emit(tables, f):
    cache = set()
    runs = Counter()
    for s in f:
        i, d, e, t, n, *v = s.split()
        i = int(i)
        n = int(n)
        V = tables[i]
        B = [tuple(map(int, v[j * n : j * n + n])) for j in range(len(V))]
        for Y in perms(V, B, int(d), int(e), t):
            if len(Y[0]) == 1:
                line = " ".join(map(str, (i, d, e, t, 1, *sum(Y, ()))))
                key, data = next(classify(tables, StringIO(line)))
                runs[key] += 1
                if key != "possible":
                    continue
            else:
                runs["many"] += 1
            L = [
                (w, Y[k]) for k, (x, a, b) in enumerate(V) for w in ([1] * a + [-1] * b)
            ]
            R = tuple(L[:2] + sorted(L[2:]))
            if R in cache:
                continue
            cache.add(R)
            print(len(cache) - 1, len(Y[0]), *(v for a, b in R for v in [a, *b]))
    print(len(cache), runs, file=sys.stderr)


if __name__ == "__main__":
    emit(readtab(open("../c2/modp.in")), sys.stdin)
