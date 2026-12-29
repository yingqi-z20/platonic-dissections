"""Compile restricted variants of the shared real-cone verifier."""

from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run, PIPE
import sys

D = Path(__file__).resolve().parent
S = D.parent / "single"
sys.path.insert(0, str(S))
from generate import cones
from sample import save, records
from time import monotonic
from io import StringIO
from augment import augment


def compile_local(tmp, mode, progs):
    H = [165379487209065, 115901460998505, 1099494850815][mode]
    src = S / "headers"
    x = (
        (src / "probe.hpp")
        .read_text()
        .replace("(U(1) << 48) - 1", f"{H}ULL")
        .replace("S[i] |= bit(h);", "S[i] |= bit(h) & ALL;")
    )
    assert f"ALL = {H}ULL" in x and "bit(h) & ALL" in x
    (tmp / "probe.hpp").write_text(x)
    x = (src / "consistency.hpp").read_text()
    x = x.replace("int c[3][48];", "int c[3][48]{};").replace(
        "U s = w.b[i]->slot[h];", "if(!(bit(h)&ALL))continue; U s = w.b[i]->slot[h];"
    )
    x = (
        x.replace(
            "    enumerate(ALL, 0);",
            """    assert(N<=56);
    for (int i=0;i<3;i++){
        U available=0;
        for(U y=ALL;y;y&=y-1)available|=bit(c[i][top(y)]);
        enumerate(ALL,0,available);
    }""",
        )
        .replace("void enumerate(U rem, U u)", "void enumerate(U rem, U u,U avail)")
        .replace("U p = by[top(rem)];", "U p = by[top(rem)]&avail;")
        .replace("u | bit(j));", "u | bit(j),avail);")
    )
    assert "bit(h)&ALL" in x and "avail" in x
    (tmp / "consistency.hpp").write_text(x)
    for key in ("radius", "front"):
        (tmp / f"{key}.hpp").write_text(
            (S / f"{key}.hpp")
            .read_text()
            .replace("headers/consistency.hpp", "consistency.hpp")
        )
    for key in progs:
        if key == "clip":
            augment(tmp)
            run(
                [
                    "c++",
                    "-std=c++17",
                    "-O3",
                    "-I",
                    str(S),
                    tmp / "clip.cpp",
                    "-o",
                    tmp / "clip",
                ],
                check=True,
            )
        else:
            x = (
                (S / f"{key}.hpp")
                .read_text()
                .replace(
                    "if(G[h][0]==1)K.push_back(h);",
                    "if((ALL&bit(h))&&G[h][0]==1)K.push_back(h);",
                )
                .replace("K.size()==8", "K.size()==4")
                .replace("ports.size()==8", "ports.size()==4")
            )
            assert "K.size()==4" in x and "ports.size()==4" in x
            (tmp / f"{key}.hpp").write_text(x)
            (tmp / f"{key}.cpp").write_text((S / f"{key}.cpp").read_text())
            run(
                ["c++", "-std=c++17", "-O3", tmp / f"{key}.cpp", "-o", tmp / key],
                check=True,
            )


def angular(tmp, Z, limit):
    args = [str(tmp / limit[0]), str(tmp / "tables"), *map(str, limit[1:4])]
    first = Z[0][2] is None
    if not first:
        args += ["0", "7504", *(map(str, limit[4:]) if len(limit) > 4 else ["next"])]
    raw = StringIO()
    for i, R, V in Z:
        if first:
            print(i, len(R), *sum(R, ()), file=raw)
        else:
            save(i, R, V, raw)
    p = run(args, text=True, input=raw.getvalue(), stdout=PIPE, stderr=PIPE, check=True)
    out = list(records(StringIO(p.stdout)))
    n = 0
    N = int((tmp / "tables").read_text().split()[2])
    for (i, R, S), s in zip(Z, p.stderr.splitlines(), strict=True):
        a, k, m, b, c, _, _ = s.split()
        assert int(a) == i and int(k) == len(R)
        if int(c):
            j, R1, W = out[n]
            n += 1
            assert i == j and R == R1 and len(W) == int(c)
            assert set(W) <= set(range(N) if first else S)
    assert n == len(out)
    print(
        *limit,
        len(out),
        sum(len(w) for i, q, w in out),
        round(monotonic() - start, 2),
        flush=True,
    )
    return out


def main(mode, wd):
    tmp = D / wd
    tmp.mkdir(exist_ok=True)
    run(["c++", "-std=c++17", "-O3", D / "pure.cpp", "-o", tmp / "pure"], check=True)
    with (tmp / "tables").open("w") as f:
        run([tmp / "pure", str(mode), "1"], stdout=f, check=True)
    print("tables", mode, (tmp / "tables").read_text().splitlines()[0], flush=True)
    compile_local(tmp, mode, ["gate", "branch", "deeper", "clip"])
    Z = [(i, R, None) for i, R in enumerate(cones())]
    assert len(Z) == 7504
    for j, step in enumerate(
        [
            ("gate", 1, 120, 28),
            ("gate", 2, 215, 190),
            ("gate", 3, 161, 670),
            ("branch", 3, 240, 1350, 32, 68),
            ("deeper", 4, 215, 3400, 62, 150),
            ("clip", 5, 237, 13500, 76, 280),
            ("clip", 6, 170, 32100, 115, 520),
        ]
    ):
        Z = angular(tmp, Z, step)
        with (tmp / f"pass{j}.out").open("w") as f:
            for i, R, T in Z:
                save(i, R, T, f)
        if not Z:
            break
    print("remaining", mode, len(Z), flush=True)


if __name__ == "__main__":
    start = monotonic()
    if not __debug__:
        raise RuntimeError("no -O")
    for a in sys.argv[1:]:
        main(int(a), "run" + a)
