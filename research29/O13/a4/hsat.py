from low import *

sys.path.insert(0, str(root.parent / "double"))
from satcomp import grid
from sat import Solver, test, ends

H = amask(452733173865)


def sat(rows, S, backend, cap, form):
    n, cs = form
    with Solver(name=backend) as solver:
        solver.append_formula(cs)
        for row in rows:
            by = {u: [] for u in H}
            for i, V in enumerate(row[:3]):
                for z in H:
                    if not V[z]:
                        continue
                    for h in right(ends(S[i]), z):
                        by[h].append(V[z])
            for t in set(tuple(v) for v in by.values()):
                solver.add_clause(list(t))
                for a, b in combinations(t, 2):
                    solver.add_clause([-a, -b])
            if solver.get_status() is False:
                return False
        solver.conf_budget(cap)
        return solver.solve_limited()


def check(src, W):
    for line in src:
        i, a, c, k, *r = map(int, line.split())
        assert k == 1 and a == 0 and c == 0
        for b in ["cadical195", "glucose4"]:
            for d in [3, 4, 6, 8, 10, 12]:
                rows, cs = grid(tuple(r), 0, d)
                ans = sat(rows, W[i][2], b, 100000, cs)
                print(i, d, len(rows), b, ans, flush=True)
                if ans is False:
                    break
            else:
                raise AssertionError(i)


if __name__ == "__main__":
    check(sys.stdin, list(load(open("inventory.txt"))))
