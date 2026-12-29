from vertex import D, sys, run

sys.path.insert(0, str(D.parent / "single"))
from augment import augment
from localize import build

S = D.parent / "single"


def make(tmp, mode, keys):
    tmp.mkdir(exist_ok=True)
    if not (tmp / "probe.hpp").exists():
        build(tmp, mode)
    for key in ["front", "radius"]:
        (tmp / f"{key}.hpp").write_text(
            (S / f"{key}.hpp")
            .read_text()
            .replace("headers/consistency.hpp", "consistency.hpp")
        )
    for key in keys:
        if key == "clip":
            augment(tmp)
        else:
            s = (S / f"{key}.hpp").read_text()
            s = (
                s[: s.index("struct Grammar")]
                + """struct Grammar{
    unsigned char slot[144]{};
    U full;
    vector<U> states;
    Grammar(const Seq&s){
       Patterns p{Table(s)};
       full=bit(p.N)-1;
       states=std::move(p.states);
       for(int i=0;i<3;i++)for(int h=0;h<48;h++)slot[48*i+h]=p.c[i][h];
    }
};
"""
                + s[s.index("struct Edge") :]
            )
            s = (
                s.replace(
                    "if(G[h][0]==1)K.push_back(h);",
                    "if((ALL&bit(h))&&G[h][0]==1)K.push_back(h);",
                )
                .replace("K.size()==8", "K.size()==4")
                .replace("ports.size()==8", "ports.size()==4")
                .replace("t.bitno[e.code]", "bit(t.slot[e.code])")
            )
            assert "K.size()==4" in s and "ports.size()==4" in s and "bitno" not in s
            (tmp / f"{key}.hpp").write_text(s)
            (tmp / f"{key}.cpp").write_text((S / f"{key}.cpp").read_text())
        run(
            [
                "c++",
                "-std=c++17",
                "-O3",
                "-I",
                tmp,
                "-I",
                S,
                "-include",
                "memory",
                '-DALG="' + key + '.hpp"',
                *(["-DBRANCH"] if key != "gate" else []),
                D / "testlane.cpp",
                "-o",
                tmp / key,
            ],
            check=True,
        )


if __name__ == "__main__":
    mode = int(sys.argv[1])
    make(D / f"q{mode}", mode, sys.argv[2:] or ["gate", "branch", "deeper", "clip"])
