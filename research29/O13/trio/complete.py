"""Reconstruct all four geometric branches of the 8+3+2 calculation."""

from verify import *
from deepen import deep, finish
from adjacent import parts
from opp import refine_o


def cases(tmp, letter):
    exe = tmp / "screen"
    L, s = invoke(tmp / "inventory", data(letter))
    L, s = invoke(exe, s, 1, 100, 20)
    if letter == "l":
        L, s = invoke(exe, s, 2, 132, 40)
        L = deep(
            L, exe, [(3, 125, 65, False), (3, 132, 100, True), (4, 150, 200, False)]
        )
        finish(L)
    elif letter == "a":
        L = deep(
            parts(L),
            exe,
            [(1, 100, 20, False), (2, 123, 45, False), (3, 162, 100, False)],
        )
        assert not L
    elif letter == "o":
        L, s = invoke(exe, s, 2, 122, 44)
        L = deep(L, exe, [(3, 155, 100, False)])
        if L:
            L = refine_o(L, exe)
        if L:
            L = deep(L, exe, [(4, 175, 200, False)])
        assert not L
    else:
        raise ValueError(letter)
    print("checked", letter, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    t = time.monotonic()
    with TemporaryDirectory(dir=D) as path:
        tmp = Path(path)
        build(tmp)
        for branch in sys.argv[1:] or "elao":
            if branch == "e":
                equal(tmp)
            else:
                cases(tmp, branch)
            print(
                "done",
                branch,
                "elapsed seconds",
                round(time.monotonic() - t, 2),
                flush=True,
            )
