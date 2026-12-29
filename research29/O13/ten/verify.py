"""Blank working tree replay of the H24 10 + 2 + 1 exclusion."""

from run import D, setup, check, run, sys, Path
from end import test
from tempfile import TemporaryDirectory
from time import monotonic

letters = ["l0", "l1", "l2", "l3", "t0", "t1", "t2", "t3", "co", "ca", "bo", "ba"]
counts = [
    [12453, 79212, 34636, 30, 5911, 4388, 2910, 6138, 21212, 25430, 16056, 42692],
    [
        11772,
        224173,
        135935,
        22,
        12907,
        12904,
        19708,
        12492,
        72108,
        88496,
        86416,
        173884,
    ],
    [11867, 142403, 60275, 15, 14654, 8494, 0, 12748, 38240, 56084, 0, 120550],
]


def verify(tmp, i):
    setup(tmp, i)
    run(
        ["c++", "-O3", "-std=c++17", D / "vertex.cpp", "-o", tmp / "vertex"], check=True
    )
    run([tmp / "vertex", str(i), tmp / f"d{i}"], check=True)
    for key, num in zip(letters, counts[i], strict=True):
        with (tmp / f"d{i}{key}.in").open() as f:
            assert sum(1 for _ in f) == num
        output = check(tmp, i, key)
        if i == 1 and key == "ba":
            assert output.name == "d1bap3.out"
            test(tmp)
        else:
            assert output.stat().st_size == 0
    print("all empty", i, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError
    start = monotonic()
    for i in map(int, sys.argv[1:] or [0, 1, 2]):
        with TemporaryDirectory(dir=D) as tmp:
            verify(Path(tmp), i)
        print("time", round(monotonic() - start, 2), flush=True)
