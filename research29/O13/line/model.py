from net import I, F
from geometry import right, closure
from sat import ends, Solver
from itertools import combinations
from collections import defaultdict


def template(s):
    X, Y, Z = map(ends, s)
    H = closure(tuple(g for m in s for g in right(ends(m), I[ends(m)[0]])))
    D = right(Z, I[Z[0]])
    assert len(H) == 12 and set(D) <= set(X) and X[0] == 0
    assert set(closure(tuple(X))) == set(X)
    assert set(closure(right(Y, I[Y[0]]) + D)) == set(H)

    def slots(W, K):
        L = defaultdict(list)
        for h in range(48):
            key = right(W, h)
            if key[0] in K:
                assert set(key) <= set(K)
                L[key].append(h)
        return list(L.items())

    res = []
    for v in range(48):
        K = right(H, v)
        if K[0] != v:
            continue
        B = [(1, J) for U, J in slots(Y, K)]
        AC = []
        for W, M in slots(X, K):
            assert set(W) <= set(K)
            C = [(2, J) for U, J in slots(Z, W)]
            assert len(C) == 2
            AC.append(((0, M), C))
        assert len(AC) == 2 and len(B) == 3
        res.append((B, AC))
    return res


def solve(rows, M, w, cap, backend):
    T = template(w)
    n = M.n
    with Solver(name=backend) as sol:
        sol.append_formula(M.cnf)

        def ex(L):
            sol.add_clause(L)
            for x, y in combinations(L, 2):
                sol.add_clause([-x, -y])

        def vals(S):
            i, H = S
            return [row[i][h] for h in H if row[i][h]]

        def gate(L, r):
            for x in L:
                ex(x + [-r])

        for row in rows:
            outside = row[3][0]
            for B, AC in T:
                n += 1
                b = n
                gate([vals(Q) for Q in B], b)
                for A, C in AC:
                    n += 1
                    c = n
                    gate([vals(Q) for Q in C], c)
                    ex(vals(A) + ([b, c, outside] if outside else [b, c]))
            if sol.get_status() is False:
                return False
        # Split the interval according to t/s >= 1.
        hit = M.front.get((F(1), False))
        parts = [[hit], [-hit]] if hit is not None else [[]]
        for a in parts:
            sol.conf_budget(cap)
            status = sol.solve_limited(assumptions=a)
            if status is not False:
                return status
        return False
