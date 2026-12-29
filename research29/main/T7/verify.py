"""Build the 3+1 verifier, run it on every configuration, check coverage."""
from pathlib import Path
from tempfile import TemporaryDirectory
from argparse import ArgumentParser
import re
import sys
import os
import hashlib

from launch import JOBS, PARTS, launch
from prepare import prepare, BASE, HERE, HEADERS

NCONFIGS = {24: 5918, 60: 57078}
COLUMNS = "configurations pairs axial A4 branches leaves depth cheap minors unresolved".split()


def require(v, msg):
    if not v:
        raise ValueError(msg)


def report(out):
    out = Path(out)
    require({f.name for f in out.glob("*.out")} ==
            {f"{n}-{i:03}.out" for n,i,m in JOBS}, "incomplete or stale output directory")
    agg = {n: dict.fromkeys(COLUMNS, 0) for n in PARTS}
    for n, i, m in JOBS:
        path = out / f"{n}-{i:03}.out"
        pattern = f"shard {i} of {m} {n}" + ''.join(r" " + k + r" ([0-9]+)" for k in COLUMNS)
        match = re.fullmatch(pattern + "\n", path.read_text())
        require(match, f"open case or invalid output in {path}")
        values = dict(zip(COLUMNS, map(int, match.groups())))
        require(values["unresolved"] == 0, f"open case in {path}")
        require(values["configurations"] == len(range(i, NCONFIGS[n], m)), f"gap in {path}")
        require(values["leaves"] >= (1 + (n == 60)) * values["branches"], f"gap in {path}")
        for k, v in values.items():
            if k == "depth":
                agg[n][k] = max(agg[n][k], v)
            else:
                agg[n][k] += v
        print(path.read_text().rstrip())
    for n,a in agg.items():
        require(a["configurations"] == NCONFIGS[n], "coverage")
        print("total", n, " ".join(f"{k} {v}" for k,v in a.items()))
    print("OK 3+1:", sum(NCONFIGS.values()), "configurations,", len(JOBS), "shards")


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("-j", type=int, default=min(4, os.cpu_count() or 1))
    p.add_argument("--sanitize", action="store_true")
    p.add_argument("--read", type=Path, help="only summarize logs from an existing run")
    p.add_argument("--out", type=Path, help="keep logs in this new directory")
    args = p.parse_args()
    if args.read:
        report(args.read)
        return
    print("CXX", os.environ.get("CXX","c++"), "sanitize", args.sanitize)
    for item in ([BASE/f for f in HEADERS+["finite_four.cpp","pair_lp.hpp"]] +
                 [HERE/f for f in ["prepare.py","launch.py","shard.cpp", "verify.py"]]):
        print(hashlib.sha256(item.read_bytes()).hexdigest(), item.name)
    with TemporaryDirectory() as tmp:
        out = args.out or Path(tmp) / "logs"
        exe = prepare(tmp, sanitize=args.sanitize)
        rc = launch(out, exe, args.j)
        require(rc == 0, "at least one open case")
        report(out)


if __name__ == "__main__":
    main()

