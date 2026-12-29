"""O13 common-axis branch with a mirror and 2 times an odd prime power."""

from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from time import monotonic
import angle, cut, end, geo, modp, space

ROOT = Path(__file__).resolve().parent


def check(tmp):
    def get(name):
        return open(tmp / name)

    def out(name):
        return open(tmp / name, "w")

    def lines(name):
        return sum(1 for _ in get(name))

    def execute(name):
        run(
            [
                "c++",
                "-std=c++17",
                "-O3",
                str(ROOT / (name + ".cpp")),
                "-o",
                str(tmp / name),
            ],
            check=True,
        )
        with out(name + ".out") as dest:
            s = run(
                [str(tmp / name)],
                stdin=None if name == "bins" else get(name + ".in"),
                stdout=dest,
                capture_output=False,
                stderr=-1,
                text=True,
                check=True,
            )
        print(name, "statistics", s.stderr.strip(), flush=True)
        print(name, "remaining", lines(name + ".out"), flush=True)

    execute("bins")
    with out("modp.in") as dst:
        modp.prepare(get("bins.out"), dst)
    print("refined layer tables", lines("modp.in"), flush=True)
    execute("modp")
    with out("spaces.out") as dst:
        space.write(get("modp.in"), get("modp.out"), dst)
    with out("lift.in") as dst:
        end.write(get("spaces.out"), get("modp.in"), get("modp.out"), dst)
    print("height rays with labels", lines("lift.in"), flush=True)
    execute("lift")
    with out("cut.out") as dst:
        cut.write(tmp, dst)
    angle.check(get("lift.in"), get("cut.out"))
    geo.verify(get("lift.in"), get("cut.out"), ROOT / "rays.json")
    print(
        "O13 mirror branch excluded for rotation torsion dividing twice an odd prime power",
        flush=True,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    start = monotonic()
    with TemporaryDirectory(dir=ROOT) as path:
        check(Path(path))
    print("seconds", round(monotonic() - start, 1))
