"""Recheck stored constructions and selected reductions. No discovery searches."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
GROUPS = {
    "new": ("research29/verify.py", "families29/verify.py --with-base",
            "research29/main/vertices/check_examples.py", "research29/main/T7/compare.py",
            "research29/index.py --check", "audit/external.py certificates/4454aa"),
    "audit": ("audit/coordinates.py", "audit/ico.py", "audit/oct_inverse.py", "audit/negative.py",
              "audit/inverse_i14.py", "audit/golden.py", "audit/grid_norm.py",
              "audit/grid_labels.py"),
    "seven": ("audit/seven.py",),
    "examples": (
        "verify.py", "certificates/connected.py", "tetra7/check.py --original",
        "tetra7/backward.py", "five/check.py", "eleven/check.py", "eleven/double.py",
        "octa5/check.py",
    ),
    "connected": ("connected/recheck.py positive",),
    "families": (
        "unbounded/check.py", "unbounded/check_even.py", "unbounded/check_connected.py",
        "fortyfive/check.py", "golden/check_all.py --joins", "smallgold/check_all.py",
    ),
    "models": (
        "unbounded/check_t11_corner.py", "unbounded/check_t11_ratio.py",
        "unbounded/check_t11_wall.py", "unbounded/check_facet_test.py",
        "unbounded/check_t21_coupled.py", "golden/small/check_local14.py",
        "golden/small/check_sixaxis.py", "octa5/profile_counts.py",
        "octa5/ico_determinants.py", "octa5/ico_sieve.py",
        "tilted/classes.py", "pairs/verify.py --only v4",
    ),
    "logic": ("decidability/verify.py",),
    "t5": ("tetra5/verify.py", "pairs/verify.py"),
    "aligned": ("triple/check.py", "regular/check.py", "hinge/check.py", "braid/check.py"),
    "arcs": ("arcs/check.py --jobs 1",),
    "local": ("twins/check.py",),
    "matched": ("twins/check.py", "twins/check_matched.py"),
    "restricted": ("connected/recheck.py negative",),
    "sat": ("octa5/check.py --models", "octa5/pairs13/verify.py",
            "unbounded/check_vertex_joint.py", "unbounded/check_t21_residual.py"),
}


def main():
    if not __debug__ or sys.version_info < (3, 10):
        raise SystemExit("Use Python >= 3.10 with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("groups", nargs="+", choices=GROUPS)
    parser.add_argument("--ubsan", action="store_true", help="C++ checks for T5 only")
    parser.add_argument("--jobs", type=int, default=1, help="Parallel charts for matched only")
    args = parser.parse_args()
    os.environ.pop("PYTHONOPTIMIZE", None)
    for group in args.groups:
        for script in GROUPS[group]:
            cmd = script.split()
            if args.ubsan and group in {"t5", "aligned", "arcs", "local", "matched"}:
                cmd.append("--ubsan")
            if cmd[0] == "twins/check_matched.py":
                cmd.extend(["--jobs", str(args.jobs)])
            print(">>>", *cmd, flush=True)
            subprocess.run([sys.executable, "-B", *cmd], cwd=ROOT, check=True)
        print("PASS group", group, flush=True)


if __name__ == "__main__":
    main()
