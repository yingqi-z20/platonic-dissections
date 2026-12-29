"""Replay from saved finite positions. No search program required."""

from exact import *


def replay(kind=0):
    start = monotonic()
    total = 0
    for b, L in enumerate(rays()):
        for k, (i, Y, S0) in enumerate(L):
            assert filename(b, k).exists()
            W = loadrows(b, k)
            assert len(set(W)) == len(W) and all(
                len(r) == 19 and all(type(x) is int for x in r) for r in W
            )
            if kind:
                from symbolic import System

                F = System(b, k)
            else:
                F = Exact(b, k)
            for row in W:
                F.position(row)
            ok = F.witness(120000)
            if kind:
                assert ok is False
            else:
                assert ok is None
            total += len(W)
            print("UNSAT", i, b, k, len(W), round(monotonic() - start, 2), flush=True)
    print("complete", "slots" if kind else "targets", total, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    print("z3", z3.get_version_string(), flush=True)
    replay(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
