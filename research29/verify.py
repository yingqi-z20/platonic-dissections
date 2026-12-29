"""Batch the finite checks for the construction manuscripts. No network needed."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
JOBS = {
    "index": ("index.py --check",),
    "T8": ("main/T8/verify.py",),
    "T16": ("main/T16/verify.py", "main/T16/check_connected.py"),
    "D14": ("D14/verify_all.py",),
    "I50": ("main/I50/verify_all.py",),
    "D100": ("../smallgold/check50.py", "main/bars/check_D100.py"),
    "I100": ("main/bars/check_I100.py",),
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("jobs", nargs="*", metavar="JOB",
                   help="choose from " + ", ".join(JOBS) + " (default all)")
    args = p.parse_args()
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        p.error("Enable assertions. Unset PYTHONOPTIMIZE and omit -O.")
    names = args.jobs or list(JOBS)
    if any(k not in JOBS for k in names):
        p.error("choose from " + ", ".join(JOBS))
    count = 0
    for k in names:
        for line in JOBS[k]:
            filename, *options = line.split()
            path = (HERE/filename).resolve()
            print("\n>>>", k, path.relative_to(HERE.parent), *options, flush=True)
            subprocess.run([sys.executable, "-B", str(path), *options],
                           check=True, cwd=HERE.parent)
            count += 1
    print("\nPASS", count, "programs. Review the geometric arguments separately.")


if __name__ == "__main__":
    main()
