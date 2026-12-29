"""Run the independent checks in this directory, without using exploratory files."""

import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
TESTS = {
    "gold": tuple(
        "gold/check_" + name + ".py"
        for name in ("d", "start", "edge", "five", "corner", "golden_steps")
    ),
    "proper": ("proper/verify.py",),
    "base": ("../golden/check_all.py", "../smallgold/check_all.py"),
}


def run(file, *args):
    path = (ROOT / file).resolve()
    print("\n--", file, *args, flush=True)
    subprocess.run(
        [sys.executable, "-B", str(path), *args], check=True, cwd=path.parent
    )


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--only", choices=tuple(TESTS), help="check one part only")
    p.add_argument("--with-base", action="store_true", help="also rerun earlier checks")
    args = p.parse_args()
    run("families.py", "--check")
    for group, files in TESTS.items():
        if args.only and group != args.only:
            continue
        if group == "base" and not (args.only or args.with_base):
            continue
        for file in files:
            run(file)
    print(
        "\nOK: the selected finite checks passed. The geometric proofs require review."
    )


if __name__ == "__main__":
    main()
