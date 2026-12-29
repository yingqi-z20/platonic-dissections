"""Proper T16, T20, T22 and T30, vertex model only. See proper.md."""
from math import gcd
from check_even import sizes, apex_choices
from check_vertex_joint import E, inv, mul, sites_at
from proper_small import G, small
from joint import feasible
from itertools import combinations


def rank(matrix):
    """Exact elementary elimination over the rationals using integer rows."""
    R = [list(v) for v in matrix]
    k = 0
    for j in range(len(R[0])):
        q = next((q for q in range(k,len(R)) if R[q][j]),None)
        if q is None:
            continue
        R[k],R[q] = R[q],R[k]
        for t in range(k+1,len(R)):
            if R[t][j]:
                v = [R[k][j]*a-R[t][j]*b for a,b in zip(R[t],R[k])]
                f = gcd(*v) or 1
                R[t] = [a//f for a in v]
        k += 1
    return k


def character(sets):
    C = [[sum((1 if j<2 else -1) for j in E if mul(s,inv(g)) in sets[g[j]])
          for g in G] for s in G]
    return rank(C)==rank([v+[1] for v in C])


def check_stars():
    # d=(0,0,4,12). A_2 must admit a partition of A4 by three right translates.
    # Test all possibilities after putting the identity in A_2.
    count = 0
    for R in combinations(G[1:],3):
        U = (E,*R)
        complements = [set(mul(a,g) for a in U) for g in G[1:]]
        if not any(len(set(U)|v|w)==12 for v,w in combinations(complements,2)):
            continue
        count += 1
        if character([[],[],U,G]):
            raise RuntimeError(('unresolved star',U))
    print('star size-four sets checked by character',count,flush=True)


def analyze(m):
    stats = [0]*4
    def witness(A):
        stats[3] += 1
        if m == 16:
            return character(A)
        return True

    for D in sizes(2*m,[0]*4):
        if any(x%2 for x in D):
            continue
        d = tuple(q//2 for q in D)
        stats[0] += 1
        if m in (20,30):
            if small(d,5):
                raise RuntimeError(('solution at n=5',d))
            stats[1] += 1
        if d in ((0,0,4,12),(0,6,12,12)):
            continue
        for i,L in apex_choices(D):
            if not set(L)<=set(G):
                continue
            stats[2] += 1
            # First try radius three, and if needed extend to six.
            if not feasible(d,i,L,3,group=G):
                continue
            if feasible(d,i,L,6,group=G,on_solution=witness):
                raise RuntimeError(('unresolved',d,i,L))
    print(m,'sizes / n=5 checks / apices (excluding two special sizes) / character cases',
          *stats,flush=True)


if __name__=='__main__':
    check_stars()
    for m in (30,22,20,16):
        analyze(m)
