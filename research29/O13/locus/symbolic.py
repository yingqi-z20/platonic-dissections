from pathlib import Path

HERE = Path(__file__).resolve().parent
from layout import *
from fractions import Fraction
import z3
import math
from subprocess import Popen, PIPE
from time import monotonic
from functools import lru_cache
from collections import Counter
from itertools import chain

slots = model()
zero = (0,) * 18


@cache
def d(i, h):
    v = [0] * 18
    if i:
        for t, g in enumerate(G[h]):
            v[6 * t + 3 * (i - 1) + abs(g) - 1] = 1 if g > 0 else -1
    return tuple(v)


@cache
def rays():
    with redirect_stdout(StringIO()):
        rows = audit23()
    return rows


class System:
    def __init__(self, b, k, mode="QF_LRA"):
        i, Y, S = rays()[b][k]
        assert S == [7825]
        self.label = (i, b, k)
        self.Y = Y
        self.s = z3.SolverFor(mode)
        self.t = z3.Real("t")
        self.weights = [z3.Real("a" + str(j)) for j in range(len(Y))]
        self.P = [z3.Real("v" + str(j)) for j in range(6)]
        for h in self.weights:
            self.s.add(h > 0)
        for j in range(6):
            self.s.add(self.P[j] == sum(-r[3 + j] * x for r, x in zip(Y, self.weights)))
        u = self.P
        self.V = tuple(dot(face(j), u[:3]) for j in range(4))
        self.W = tuple(dot(face(j), u[3:]) for j in range(4))
        V, W = self.V, self.W
        D = [W[0] - V[0], 2 * W[2] - V[2]]
        self.M = (W[0], W[1], 2 * W[2], V[3] + D[b])
        self.s.add(self.t >= 3 * W[1], D[b] <= D[1 - b], D[b] >= 0, V[3] >= D[b])
        for r in Y:
            v = [-x for x in r[3:6]]
            w = [-x for x in r[6:]]
            for j in range(4):
                assert (dot(face(j), w) - dot(face(j), v)) * (1 if j < 2 else -1) >= 0
        assert any(dot(face(1), r[6:]) < dot(face(1), r[3:6]) for r in Y)
        self.rules = {}
        self.rows = set()
        self.stack = []
        self.memo = {}
        self.expressions = {}

    def at(self, q):
        if q not in self.memo:
            self.memo[q] = tuple(
                sum(
                    (v * x for v, x in zip(q[6 * j : 6 * j + 6], self.P) if v),
                    z3.IntVal(0),
                )
                for j in range(3)
            )
        return self.memo[q]

    def key(self, h, q):
        if q == zero:
            return z3.BoolVal(G[h][0] == 1)
        L = (h, q)
        if L not in self.rules:
            x = z3.Bool("x" + str(len(self.rules)))
            self.rules[L] = x
            y = mul(h, self.at(q))
            g = G[h][0]
            for j in range(4):
                f = face(j)
                u = dot(f, y)
                if f[abs(g) - 1] * (1 if g > 0 else -1) > 0:
                    self.s.add(
                        z3.Implies(x, u <= 0), z3.Implies(x, u > self.M[j] - self.t)
                    )
                else:
                    self.s.add(z3.Implies(x, u >= self.M[j]), z3.Implies(x, u < self.t))
        return self.rules[L]

    def position(self, pos):
        if pos in self.rows:
            return
        self.rows.add(pos)
        r, q = pos[0], tuple(pos[1:])
        assert r in range(4) and len(q) == 18
        active = []
        for j in range(4):
            e = dot(face(j), self.at(q))
            active.extend([e <= 0, e > -self.t])
        L, allowed = slots[r]
        boxes = []
        for j, (targets, hs) in enumerate(L):
            i = 0 if j < 2 else 1 if j < 5 else 2
            C = [self.key(h, add(q, d(i, h))) for h in hs]
            self.s.add(z3.AtMost(*C, 1))
            boxes.append(z3.Or(*C))
        # If empty, either the point is outside or none of the permitted labels can be active.
        ok = z3.Or(
            *(
                z3.And(*[w if m >> j & 1 else z3.Not(w) for j, w in enumerate(boxes)])
                for m in allowed
            )
        )
        self.s.add(z3.If(z3.And(active), ok, z3.Not(z3.Or(boxes))))

    def witness(self, quick=0):
        self.s.set(timeout=quick)
        answer = self.s.check()
        if answer == z3.unsat:
            return False
        if answer != z3.sat:
            raise RuntimeError(answer)
        m = self.s.model()
        vals = [m.eval(x).as_fraction() for x in self.P + [self.t]]
        z = math.lcm(*(x.denominator for x in vals))
        a = [int(x * z) for x in vals]
        g = math.gcd(*a)
        return [x // g for x in a]


class Oracle:
    def __init__(self, limit, exe="positions"):
        self.p = Popen(
            [str(HERE / exe), str(limit), "0", "print"],
            cwd=HERE,
            stdin=PIPE,
            stdout=PIPE,
            text=True,
        )
        header(self.p.stdin)

    def ask(self, label, v):
        assert max(map(abs, v)) < 10**13
        print(*label, *v, file=self.p.stdin, flush=True)
        data = list(map(int, self.p.stdout.readline().split()))
        assert tuple(data[:3]) == label
        return [
            tuple(map(int, self.p.stdout.readline().split())) for _ in range(data[3])
        ], data[4]

    def close(self):
        self.p.stdin.close()
        assert not self.p.wait()


def run(b, j, limit=30000, steps=90, store=True):
    start = monotonic()
    p = System(b, j)
    oracle = Oracle(limit)
    history = []
    for n in range(steps):
        v = p.witness(20000)
        if v is False:
            print(
                "EMPTY",
                p.label,
                n,
                len(p.rows),
                len(p.rules),
                round(monotonic() - start, 3),
                flush=True,
            )
            break
        W, d0 = oracle.ask(p.label, v)
        freq = len(p.rows)
        for row in W:
            p.position(row)
        delta = len(p.rows) - freq
        print(
            p.label,
            n,
            len(W),
            delta,
            d0,
            v,
            len(p.rows),
            len(p.rules),
            round(monotonic() - start, 3),
            flush=True,
        )
        if not W or delta == 0:
            break
        history.append((v, W))
    oracle.close()
    if store:
        import json

        (HERE / f"trial{b}-{j}.json").write_text(json.dumps(history))
    return v is False


if __name__ == "__main__":
    run(*map(int, sys.argv[1:]))
