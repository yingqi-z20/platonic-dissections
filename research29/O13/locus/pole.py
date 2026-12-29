from early import *
from verifyhigh import orbit
from center import mul
from itertools import combinations


def scale(d, k):
    return tuple(x * k for x in d)


def mask(A):
    return sum(1 << a for a in A)


class Pole(Early):
    def __init__(self, i, s, R):
        super().__init__(i, s, R)
        A, B, C = self.groups
        orbit(list(map(mask, self.groups)))
        V, W, n, b, c = self.bounds
        assert min(map(min, V + W)) >= 0
        assert any(mul(a, face(n)) == minus(face(n)) for a in A)
        assert all(mul(I[g], face(n)) in (face(c), minus(face(c))) for g in C)
        assert all(mul(I[g], face(n)) in (face(b), minus(face(b))) for g in B)
        self.M[c] = scale(W[c], 2)
        self.s.add(self.nonpos(sub(V[c], self.M[c])))
        if (
            max(V[n]) > 0
            and max(V[b]) > 0
            and min(sub(W[b], V[b])) >= 0
            and W[b] != V[b]
            and max(W[c]) > 0
        ):
            for j in range(4):
                self.s.add(
                    self.nonpos(
                        sub(
                            scale(self.M[j], 6),
                            scale(self.t, 3 + dot(face(n), face(j))),
                        )
                    )
                )

    def lower(self, v):
        ans = super().lower(v)
        c = self.bounds[-1]
        ans[c] = 2 * dot(face(c), v[3:6])
        return ans


def main():
    for i, s, R in cases():
        if sys.argv[1:] and str(i) not in sys.argv[1:]:
            continue
        p = HERE / f"plain{i}-{s}.json"
        seed = list(map(tuple, json.loads(p.read_text()))) if p.exists() else []
        print(
            "complete",
            i,
            s,
            run(Pole(i, s, R), f"pole{i}-{s}.json", limit=230000, seed=seed),
            flush=True,
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("no -O")
    main()
