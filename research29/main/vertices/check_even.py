"""Finite checks of necessary conditions for even vertex shifts.

python-sat is used, with unrestricted final calls.
"""
from itertools import combinations_with_replacement
import sys
from check_odd import (
    viable, reachable, parent_rows, first, possible,
    apex_choices, INDEX, listed, feasible,
)


def minimum(m):
    # Even when n is nonintegral, N=ceil(n)-3,...,ceil(n)-1 can be used.
    return next(n for n in range(4, 2*m+1)
                if all(4*(j+1)*(j+2)*(j+3)%m == 0 for j in range(n-3,n)))


def sizes(m, audit):
    n = minimum(m)
    for d in combinations_with_replacement(range(25),4):
        if sum(d) != m:
            continue
        audit[0] += 1
        if any(q*((24*k+m-1)//m) > 24 for k,q in enumerate(reversed(d),1)):
            continue
        audit[1] += 1
        rows = parent_rows(d)
        if not first(rows) or not viable(d):
            continue
        audit[2] += 1
        sums = reachable(d)
        rows = [v for v in rows if all(24-a in sums for a in v)]
        if not possible(rows, min(4,n-2)):
            continue
        audit[3] += 1
        yield d


def verify(m):
    audit = [0]*4
    count = 0
    special = 0
    for d in sizes(m,audit):
        cases = list(apex_choices(d))
        print('d',m,d,len(cases),flush=True)
        for i,labels in cases:
            count += 1
            ids = tuple(INDEX[g] for g in labels)
            radius = 3
            if ((d == (0,6,8,12) and ids in ((0,6,11),(0,11,19),(0,19,21)))
                    or (d == (2,5,8,11) and ids == (0,3,4))
                    or (d == (0,2,8,12) and ids in ((0,11,19),(0,2,21,23)))
                    or (d == (0,6,8,8) and ids == (0,1,15))):
                radius = 5
            if (d,ids) == ((0,6,8,8),(0,1,15)):
                assert i == 2 and m == 22
                if listed(d,i,labels,4,exclude_t22=True):
                    raise RuntimeError('T22 group reduction failed')
                special += 1
                continue
            names = {
                (2,2,8,10): {(0,11,19),(0,2,21,23)},
                (2,3,8,9): {(0,11,19)},
                (2,4,6,10): {(0,2,21,23)},
                (2,4,8,8): {(0,5,19),(0,11,19),(0,2,21,23)},
                (2,5,7,8): {(0,8,12)},
                (2,6,6,8): {(0,8,12)},
                (4,4,6,8): {(0,2,6),(0,2,12),(0,8,12),(0,2,19,22)},
                (4,6,8,8): {(0,11,19)}
            }
            if (d,ids) == ((2,2,8,10),(0,11,19)):
                radius = 4
            assert radius <= minimum(m)-2
            engine = listed if ids in names.get(d,()) else feasible
            if engine(d,i,labels,radius):
                raise RuntimeError(('unresolved',m,d,i,ids))
    if special != int(m==22):
        raise RuntimeError('wrong number of exceptional cases')
    print(m,'min n',minimum(m),'sorted / rank / first+weights / corner',
          *audit,'apices',count,'deferred',special,flush=True)


if __name__=='__main__':
    supported = [m for m in range(96,48,-2) if m not in (72,60)] + [46,38,34,26,22]
    selected = list(map(int, sys.argv[1:])) or supported
    if not set(selected) <= set(supported):
        raise SystemExit(f"Supported cases are {supported}.")
    for m in selected:
        verify(m)
