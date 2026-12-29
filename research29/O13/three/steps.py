from make import D, make, sys, run
from pathlib import Path

tests = [
    ("gate", 2, 162, 128, -1, 0),
    ("gate", 3, 150, 456, 0, 0),
    ("branch", 3, 205, 950, 24, 42),
    ("deeper", 4, 178, 2320, 40, 85),
    ("clip", 4, 225, 5100, 66, 151),
    ("clip", 5, 173, 9600, 86, 205),
]


def one(tmp, i, spec, at=0, stop=6):
    label = f"cx6{i}s.in"
    for j, step in enumerate(spec[at:stop], at):
        key, *args = step
        base = tmp.parent
        src = (tmp / f"lane{j - 1}.txt") if j else base / f"pre{i}.txt"
        if not src.stat().st_size:
            break
        log = tmp / f"lane{j}.log"
        with (
            src.open("rb") as f,
            (tmp / f"lane{j}.txt").open("w") as h,
            log.open("w") as l,
        ):
            run(
                [
                    tmp / key,
                    base / "r.in",
                    base / label,
                    *map(str, args),
                    "0",
                    "1100000",
                ],
                stdin=f,
                stdout=h,
                stderr=l,
                check=True,
            )
        print(i, j, log.read_text().splitlines()[-1], flush=True)


if __name__ == "__main__":
    i = int(sys.argv[1])
    tmp = D / f"q{i}"
    make(tmp, i, ["gate", "branch", "deeper", "clip"])
    one(tmp, i, tests, *map(int, sys.argv[2:]))
