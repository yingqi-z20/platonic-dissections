"""Run all finite checks for the proper 6n family, including the full rank count."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import check_shapes
import proof_bound


def main():
    assert __debug__
    root = Path(__file__).resolve().parent
    check_shapes.main()
    proof_bound.main()
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "proper6n"
        subprocess.run(
            ["c++", "-std=c++17", "-O3", str(root / "finite.cpp"), "-o", str(exe)],
            check=True,
        )
        need = (root / "need.txt").read_bytes()
        result = subprocess.run(
            [str(exe)], input=need, stdout=subprocess.PIPE, check=True
        )
        assert result.stdout == (root / "small.expected").read_bytes()
        assert [line.split()[0] for line in result.stdout.splitlines()] == need.split()
        print(
            "OK: all",
            len(need.split()),
            "direct residue checks matched, including the witnesses",
        )


if __name__ == "__main__":
    main()
