"""Finite verification for Tm, vertex shifts only. See README.md.
Uses python-sat for the same joint constraints as vertex_large.md.
"""
import sys
from itertools import combinations_with_replacement, product
from math import gcd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'unbounded'))
from check_vertex_counts import first, parent_rows, possible
from check_vertex_joint import apex_choices, feasible, reachable, INDEX
from joint import feasible as listed


def viable(d):
    """Returns False only when a sequence of integral hyperplanes cuts all profiles."""
    cap = 96 // sum(d)
    bounds = [min(4*cap, 24//q) if q else 0 for q in d]
    profiles = [r for r in product(*(range(b+1) for b in bounds))
                if sum(r) <= 4*cap and sum(a*b for a,b in zip(r,d)) == 24]
    for norm in range(1,5):
        for prefix in product(*(range(-norm,norm+1) if q else (0,) for q in d[:3])):
            if not profiles:
                return False
            w = (*prefix,-sum(prefix))
            if max(map(abs,w)) != norm or gcd(*w) > 1:
                continue
            scores = [sum(a*b for a,b in zip(w,r)) for r in profiles]
            if min(scores) >= 0:
                profiles = [r for r,val in zip(profiles,scores) if not val]
    return bool(profiles)


def sizes(m, audit):
    for d in combinations_with_replacement(range(m+1),4):
        if sum(d) != m:
            continue
        audit[0] += 1
        if any(q*(k+2) > 24 for k,q in enumerate(reversed(d))):
            continue
        audit[1] += 1
        if not viable(d):
            continue
        audit[2] += 1
        sums = reachable(d)
        rows = [row for row in parent_rows(d) if all(24-a in sums for a in row)]
        if not first(rows) or not possible(rows,4):
            continue
        audit[3] += 1
        yield d


def verify(m):
    audit = [0]*4
    tests = 0
    for d in sizes(m,audit):
        cases = list(apex_choices(d))
        print(m,d,len(cases),flush=True)
        for i,labels in cases:
            tests += 1
            ids = tuple(INDEX[g] for g in labels)
            radius = 3
            if d == (0,3,6,12) and ids in ((0,6),(0,2,15,17),(0,5,20,22)):
                radius = 5
            engine = listed if (d,ids) == ((1,5,5,8),(0,8,12)) else feasible
            if engine(d,i,labels,radius):
                raise RuntimeError(('unresolved',m,d,i,tuple(INDEX[g] for g in labels)))
    print(m,'sorted / rank / weights / corner',*audit,'apices',tests,'survivors 0',flush=True)


if __name__=='__main__':
    supported = (23,21,19,17)
    selected = tuple(map(int, sys.argv[1:])) or supported
    if not set(selected) <= set(supported):
        raise SystemExit("Supported cases are 17 19 21 23.")
    for m in selected:
        verify(m)
