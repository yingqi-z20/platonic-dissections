"""Optional discovery of the exact certificate. SciPy is not used during verification."""

from geo import *
import numpy as np
from scipy.optimize import linprog
from math import sqrt
import json


def find(rows, r):
    X = np.zeros((len(rows), 25))
    for i, g in enumerate(rows):
        for j, (a, b) in g.items():
            X[i, j] = a + sqrt(r) * b
    w = np.zeros(25)
    w[24] = 1
    Y = X[:, 24].copy()
    X[:, 24] = -1
    s = linprog(w, A_ub=X, b_ub=Y, bounds=(None, None), method="highs-ds")
    if s.status == 3 or s.success and s.fun < 1e-7:
        return None
    assert s.success, s
    for eps in (1e-10, 0, 1e-8, 1e-6):
        J = [i for i, x in enumerate(s.ineqlin.marginals) if x < -eps]
        if verify_ray(rows, J, r):
            return J
    raise RuntimeError(("Try another active basis", J, s.fun))


def rec(R, target, r, d=0, path=()):
    W = find(R, r)
    if W is not None:
        return W
    if d == 4:
        raise ValueError(("feasible", path))
    return [
        rec(R + target(ORDER[d], j), target, r, d + 1, path + (j,)) for j in range(13)
    ]


if __name__ == "__main__":
    D = {}
    for (num, u, v, G), E in scenarios(open("lift.in"), open("cut.out")):
        key = str((num, u, v, G))
        print(len(D), key, flush=True)
        W = build(u, v, G, E)
        D[key] = rec(*W)
        check_tree(*W, D[key])
        if len(D) % 25 == 0:
            json.dump(D, open("partial.json", "w"), separators=(",", ":"))
    json.dump(D, open("rays.json", "w"), separators=(",", ":"))
    verify(open("lift.in"), open("cut.out"), "rays.json")
