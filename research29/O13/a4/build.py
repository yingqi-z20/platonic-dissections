from pathlib import Path
from subprocess import run

D = Path(__file__).resolve().parent


def build(tmp):
    c = D.parent / "single" / "headers"
    H = "452733173865ULL"
    s = (
        (c / "probe.hpp")
        .read_text()
        .replace("(U(1) << 48) - 1", H)
        .replace("S[i] |= bit(h);", "S[i] |= (bit(h) & ALL);")
    )
    assert "ALL = " + H in s and "bit(h) & ALL" in s
    (tmp / "probe.hpp").write_text(s)
    s = (
        (c / "consistency.hpp")
        .read_text()
        .replace(
            "U s = w.b[i]->slot[h];",
            "if(!(bit(h)&ALL))continue; U s = w.b[i]->slot[h];",
        )
    )
    s = s.replace("int c[3][48];", "int c[3][48]{};")
    assert s.count("bit(h)&ALL") == 1 and "int c[3][48]{};" in s
    (tmp / "consistency.hpp").write_text(s)
    run(
        [
            "c++",
            "-std=c++17",
            "-O3",
            "-I",
            str(tmp),
            str(D / "trial.cpp"),
            "-o",
            str(tmp / "trial"),
        ],
        check=True,
    )


if __name__ == "__main__":
    q = D / "tmp"
    q.mkdir(exist_ok=True)
    build(q)


def compile_gates(tmp, mode="gate"):
    s = D.parent / "single"
    (tmp / "front.hpp").write_text(
        (s / "front.hpp")
        .read_text()
        .replace("headers/consistency.hpp", "consistency.hpp")
    )
    (tmp / "radius.hpp").write_text(
        (s / "radius.hpp")
        .read_text()
        .replace("headers/consistency.hpp", "consistency.hpp")
    )
    for key in [mode]:
        text = (
            (s / f"{key}.hpp")
            .read_text()
            .replace(
                "if(G[h][0]==1)K.push_back(h);",
                "if((ALL&bit(h))&&G[h][0]==1)K.push_back(h);",
            )
            .replace("K.size()==8", "K.size()==2")
            .replace("ports.size()==8", "ports.size()==2")
        )
        assert "K.size()==2" in text and "ports.size()==2" in text
        (tmp / f"{key}.hpp").write_text(text)
        (tmp / f"{key}.cpp").write_text((s / f"{key}.cpp").read_text())
        run(
            ["c++", "-std=c++17", "-O3", str(tmp / f"{key}.cpp"), "-o", str(tmp / key)],
            check=True,
        )
