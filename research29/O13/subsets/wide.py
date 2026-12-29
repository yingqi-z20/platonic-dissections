"""H=48, orbit partitions with only one group at an orbit."""

from edge import lines
from local import D, S, run, Path, sys, TemporaryDirectory, augment, PIPE, monotonic
import re


def make(tmp, keys):
    src = S / "headers"
    for file in ("probe.hpp",):
        (tmp / file).write_text((src / file).read_text())
    (tmp / "policy.hpp").write_text((D / "policy.hpp").read_text())
    x = (src / "consistency.hpp").read_text()
    x = (
        x[: x.index("struct Patterns")]
        + '#include "policy.hpp"\n'
        + x[x.index("struct Network") :]
    )
    x = (
        x.replace("const Patterns", "const Grammar")
        .replace("bit(p.c[i][e.h])", "p.label(i,e.h)")
        .replace("count[64]", "count[128]")
        .replace("top(v.slot)", "first(v.slot)")
    )
    x = (
        x[: x.index("    for (U x : p.states)")]
        + "    p.query(maybe,req,yes,always);\n"
        + x[x.index("    if (!m.interior") :]
    )
    x = (
        x[: x.index("      for (U x : p.states)")]
        + "      p.query(maybe,req,a,b);\n"
        + x[x.index("      if (a == req)") :]
    )
    x = re.sub(r"\bU\b", "W", x)
    (tmp / "consistency.hpp").write_text(x)
    for key in ("radius", "front"):
        (tmp / f"{key}.hpp").write_text(
            (S / f"{key}.hpp")
            .read_text()
            .replace("headers/consistency.hpp", "consistency.hpp")
        )
    for key in keys:
        if key == "clip":
            augment(tmp)
        elif key == "border":
            (tmp / "border.cpp").write_text((D / "border.cpp").read_text())
        else:
            x = (S / f"{key}.hpp").read_text()
            x = x[: x.index("struct Grammar")] + x[x.index("struct Edge") :]
            a = x.index("   bool shared")
            y = x[a:]
            y = (
                y[: y.index("      for(U S:t.states)")]
                + "      t.query(may,must,some,every);\n"
                + y[y.index("      if(!must&&!active[p])") :]
            )
            y = re.sub(r"\bU\b", "W", y)
            y = y.replace("bit(top(w))", "column(first(w))").replace(
                "t.bitno[e.code]", "t.number(e.code)"
            )
            assert ".states" not in y and ".bitno" not in y
            (tmp / f"{key}.hpp").write_text(x[:a] + y)
            (tmp / f"{key}.cpp").write_text((S / f"{key}.cpp").read_text())
        run(
            ["c++", "-std=c++17", "-O3", "-I", S, tmp / f"{key}.cpp", "-o", tmp / key],
            check=True,
        )


def border(tmp):
    Z = (D / "allint.txt").read_text().splitlines()
    with (tmp / "tableE").open("w") as f:
        print(len(Z), file=f)
        for line in Z:
            print(*line.split()[:3], file=f)
    with (tmp / "rays").open("w") as f:
        for x in lines():
            print(len(x), *sum(x, ()), file=f)
    for j, (d, c, n) in enumerate(
        [(1, 100, 30), (2, 148, 85), (3, 175, 160), (4, 175, 580)]
    ):
        args = [tmp / "border", tmp / "tableE", tmp / "rays", str(d), str(c), str(n)]
        if j:
            args.append(tmp / f"border{j - 1}.out")
        out = tmp / f"border{j}.out"
        with out.open("w") as f:
            run(args, stdout=f, check=True)
        if not out.stat().st_size:
            return


if __name__ == "__main__":
    tmp = D / "wide"
    tmp.mkdir(exist_ok=True)
    make(tmp, sys.argv[1:])
    if "border" in sys.argv[1:]:
        border(tmp)
