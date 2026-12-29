"""Consistency checks for the archived outputs. Does not re-run the proof."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from prepare import HERE, BASE, HEADERS
from verify import JOBS, report, require
from prior import PY, CPP


def compare_run(filename):
    lines = (HERE / filename).read_text().splitlines(keepends=True)
    start = next(i for i, line in enumerate(lines) if line.startswith("shard "))
    if filename != "gcc.log":
        sources = [BASE / f for f in HEADERS + ["finite_four.cpp", "pair_lp.hpp"]]
        sources += [HERE / f for f in ["prepare.py", "launch.py", "shard.cpp", "verify.py"]]
        require(lines[1:start] ==
                [f"{sha256(p.read_bytes()).hexdigest()} {p.name}\n" for p in sources],
                f"{filename}: source drift")
        require(lines[0].endswith("sanitize " + str(filename == "gnu.log") + "\n"),
                f"{filename}: build type")
    rows = lines[start:start+len(JOBS)]
    with TemporaryDirectory() as folder:
        for line, (n, i, m) in zip(rows, JOBS):
            (Path(folder) / f"{n}-{i:03}.out").write_text(line)
        buf = StringIO()
        with redirect_stdout(buf):
            report(folder)
        require(buf.getvalue() == "".join(lines[start:]), f"{filename}: totals")
    print(filename, len(rows), "shards,",
          sum(int(r.split(" leaves ")[1].split()[0]) for r in rows), "leaves,",
          max(int(r.split(" depth ")[1].split()[0]) for r in rows), "max depth, zero open")
    return [line.split(" leaves ")[0] for line in rows]


def main():
    reference = compare_run("gcc.log")
    for filename in ("apple.log", "gnu.log"):
        require(compare_run(filename) == reference, f"{filename}: discrete cases changed")
    old = (HERE / "old-branches.txt").read_text().splitlines()
    samples = (HERE / "samples.log").read_text().splitlines()
    require(len(samples) == len(old) == 13, "sample count")
    for i, (case, out) in enumerate(zip(old, samples), 1):
        require(out.startswith(f"choice {i} {case.split()[1]} configurations ") and
                out.endswith(" unresolved 0"), case)
    prior = (HERE / "prior.log").read_text().splitlines()
    require([line for line in prior if line.startswith("exit 0 ")] ==
            ["exit 0 " + name for name in PY + CPP], "missing prior program")
    require(prior[-1] == "OK 18 prior programs", "prior run interrupted")
    require("TOTAL 5050 bad 0" in prior, "three-preimage result")
    # prior.py prints the three final stdout totals before the tail of stderr.
    offset = prior.index("checking finite_pair") + 1
    pairs = prior[offset:offset+3]
    for row, group, count in zip(pairs, ("24 0", "24 1", "60 0"), (4992, 3828, 61092)):
        require(row.startswith(group+" packets ") and row.endswith(" unresolved 0")
                and f" tests {count} leaves " in row, "two-pair result")
    print("OK: matching discrete cases across all builds, 13 samples, 18 prior programs")


if __name__ == "__main__":
    main()

