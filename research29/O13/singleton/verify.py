"""Complete 11+1+1 replay, using a new directory per group."""

from tempfile import TemporaryDirectory
from time import monotonic
from setups import D, Path, prepare, hops, first, schedules, sys

expected = {
    "l": [9895, 32336, 18482],
    "a": [12306, 41854, 36964],
    "o": [5760, 19984, 0],
    "a0": [3400, 8888, 18482],
    "o1": [1440, 2752, 0],
    "a2": [1440, 2752, 0],
    "a3": [1232, 8880, 0],
}


def replay(tmp, mode):
    prepare(tmp, mode)
    hops(tmp, mode)
    for k, counts in expected.items():
        path = tmp / f"s{mode}{k}.in"
        n = len(path.read_text().splitlines()) if path.exists() else 0
        assert counts[mode] == n
        if n:
            result = first(tmp, mode, k, schedules[:3])
            assert result and not result.stat().st_size
    print("all empty", mode, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError
    start = monotonic()
    for m in map(int, sys.argv[1:] or [0, 1, 2]):
        with TemporaryDirectory(dir=D) as tmp:
            replay(Path(tmp), m)
        print("seconds", round(monotonic() - start, 2), flush=True)
