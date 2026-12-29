"""Generate or check position lists on the original, unsplit cones."""

from exact import *
from layout import header
from verifyhigh import records, rank
from subprocess import Popen, PIPE
from center import dot


def cases(name="ad", level=5):
    for p in range(4):
        for i, R, L in records(open(f"{name}{p}.out")):
            if rank(R) >= level:
                for s in L:
                    yield i, s, R


class Early(Exact):
    def __init__(self, i, s, Y):
        A, B, C, H, n, b, c = info(s)
        self.groups = A, B, C
        self.outputs = sorted({right(H, h) for h in range(48)})
        self.label = (i, s, 0)
        self.s = z3.SolverFor("QF_LRA")
        self.basis = [tuple(-x for x in v[3:]) + (0,) for v in Y]
        self.basis.append((0,) * 6 + (1,))
        self.vars = z3.Reals(" ".join("r" + str(i) for i in range(len(self.basis))))
        self.values = {}
        self.cache = {}
        self.measure = {}
        self.rows = set()
        self.s.add(*(z > 0 for z in self.vars))
        V, W = [
            [tuple(dot(face(j), r[h : h + 3]) for r in self.basis) for j in range(4)]
            for h in (0, 3)
        ]
        self.M = [tuple(map(max, u, v)) for u, v in zip(V, W)]
        assert all(x == u or x == v for u, v, x in zip(V, W, self.M))
        scale = tuple(map(max, zip(*self.M)))
        assert scale in self.M
        self.t = scale[:-1] + (1,)
        self.bounds = V, W, n, b, c

    def lower(self, v):
        return [max(dot(face(j), v[:3]), dot(face(j), v[3:6])) for j in range(4)]


class Probe(Oracle):
    def __init__(self, s, limit):
        self.p = Popen(
            [str(HERE / "flexible"), str(limit), "0", "print", "project"],
            cwd=HERE,
            stdin=PIPE,
            stdout=PIPE,
            text=True,
        )
        header(self.p.stdin, s)


def run(F, name, steps=350, limit=90000, seed=()):
    t = monotonic()
    p = HERE / name
    rows = list(map(tuple, json.loads(p.read_text()))) if p.exists() else seed
    oracle = Probe(F.label[1], limit)
    try:
        for m in range(steps):
            for pos in rows:
                F.position(pos)
            p.write_text(json.dumps(sorted(F.rows), separators=(",", ":")))
            v = F.witness()
            print(
                F.label,
                m,
                len(F.rows),
                len(F.cache),
                len(F.values),
                round(monotonic() - t, 2),
                v,
                flush=True,
            )
            if v is None:
                return True
            rows, k0 = oracle.ask(F.label, (*v, *F.lower(v)))
            if not set(rows) - F.rows:
                print("insufficient", F.label, k0, len(rows), flush=True)
                return False
    finally:
        oracle.close()
    return False


if __name__ == "__main__":
    assert __debug__
    for i, s, R in cases():
        if sys.argv[1:] and str(i) not in sys.argv[1:]:
            continue
        print("complete", i, s, run(Early(i, s, R), f"plain{i}-{s}.json"), flush=True)
