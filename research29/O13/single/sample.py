from collections import Counter
from random import Random
from math import gcd
from pathlib import Path

rng = Random(18)


def records(stream):
    for s in stream:
        i, k, *v = map(int, s.split())
        R = [tuple(v[9 * j : 9 * j + 9]) for j in range(k)]
        assert len(v) == 9 * k + 1 + v[9 * k]
        yield i, R, v[9 * k + 1 :]


def save(i, R, S, f):
    print(i, len(R), *sum(R, ()), len(S), *S, file=f)


def allj():
    for j in range(4):
        with open(f"j{j}.out") as f:
            yield from records(f)


if __name__ == "__main__":
    data = list(allj())
    sel = sorted(rng.sample(range(len(data)), 120))
    for f in ["test", "mid", "rand"]:
        with open(f + ".part", "w") as out:
            for x in sel:
                i, R, S = data[x]
                if f == "test":
                    save(i, R, S, out)
                    continue
                t = (
                    [rng.randint(97, 100000) for _ in R]
                    if f == "rand"
                    else [1] * len(R)
                )
                v = tuple(sum(x * y for x, y in zip(Z, t)) for Z in zip(*R))
                save(i, [tuple(x // gcd(*v) for x in v)], S, out)
