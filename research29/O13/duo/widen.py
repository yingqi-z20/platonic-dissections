from pathlib import Path

D = Path(__file__).resolve().parent
src = D.parent / "certificate"


def build(folder=D):
    s = (src / "consistency.hpp").read_text()
    s = s.replace('#include "probe.hpp"', '#include "../certificate/probe.hpp"')
    s = s.replace(
        "struct Patterns {",
        """using W=unsigned __int128;
W wide(int i){return W(1)<<i;}
int first(W x){assert(x);return U(x)?top(U(x)):64+top(U(x>>64));}
int sizew(W x){return pop(U(x))+pop(U(x>>64));}
struct Patterns {""",
    )
    s = s.replace(
        "U by[48]{}, mask[64]{};", "W by[48]{},conflict[128]{}; U mask[128]{};"
    ).replace("  vector<U> states;", "")
    s = s.replace("assert(N < 64);", "assert(N < 128);").replace(
        " |= bit(N);", " |= wide(N);"
    )
    i = s.index("    enumerate(ALL")
    j = s.index("struct Network")
    s = s[:i] + (folder / "explore.inc").read_text() + s[j:]
    s = s.replace("U slot;", "W slot;").replace("bit(p.c", "wide(p.c")
    s = (
        s.replace("U maybe", "W maybe")
        .replace("U yes", "W yes")
        .replace("U req", "W req")
        .replace("U a = 0, b", "W a = 0, b")
        .replace("~U(0)", "~W(0)")
        .replace("U s = b", "W s = b")
    )
    i = s.index("    for (U x : p.states)")
    j = s.index("    if (!m.interior", i)
    s = s[:i] + "    p.status(req,maybe,yes,always);\n" + s[j:]
    i = s.index("      for (U x : p.states)")
    j = s.index("      if (a == req)", i)
    s = s[:i] + "      p.status(req,maybe,a,b);\n" + s[j:]
    s = s.replace("count[64]", "count[128]").replace("top(v.slot)", "first(v.slot)")
    (folder / "wide.hpp").write_text(s)
    (folder / "screen.cpp").write_text(
        (src / "screen.cpp").read_text().replace("consistency.hpp", "wide.hpp")
    )


if __name__ == "__main__":
    build()
