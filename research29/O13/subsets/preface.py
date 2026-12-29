from pathlib import Path
from subprocess import run
import sys

D = Path(__file__).resolve().parent
S = D.parent / "single"
sys.path.insert(0, str(S))
from generate import cones


def prepare(tmp, source=D / "inter.txt"):
    raw = source.read_text().splitlines()
    with (tmp / "tables").open("w") as dst:
        print("pure", 4, len(raw), 1, file=dst)
        for line in raw:
            print(*line.split()[:3], file=dst)
    run(
        ["c++", "-std=c++17", "-O3", "-I", tmp, D / "actual.cpp", "-o", tmp / "actual"],
        check=True,
    )
    with (tmp / "rA.in").open("w") as dst:
        for i, R in enumerate(cones()):
            print(i, len(R), *sum(R, ()), file=dst)
    with (tmp / "rA.in").open() as src, (tmp / "rB.in").open("w") as dst:
        run([tmp / "actual", tmp / "tables"], stdin=src, stdout=dst, check=True)


if __name__ == "__main__":
    prepare(D / "wide")
