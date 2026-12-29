"""Final two exact-cover checks for proper T30 in proper.md."""
from itertools import combinations, permutations
from pysat.solvers import Solver
from proper_small import E,G,points


def cover(slots):
    with Solver('cadical195') as sat:
        for L in sorted({tuple(v) for v in slots.values()}):
            sat.add_clause(list(L))
            for a,b in combinations(L,2):
                sat.add_clause([-a,-b])
        if sat.solve() is not False:
            raise RuntimeError('unexpected solution')


def corner(b,r=3):
    # Truncate with the coordinate 0 surplus.
    V = [(0,*x) for n in range(r+1) for x in points(n,3)]
    occ = {(x,g):[] for x in V for g in G}
    C = [g for g in G if g.index(0) in (0,b)]
    rows = set()
    for y in V:
        for h in G:
            hits = []
            for i in E:
                x = list(y)
                x[i] += i!=0
                for p in [[],C,G,G][h[i]]:
                    v = (tuple(x),tuple(p[j] for j in h))
                    if v in occ:
                        hits.append(v)
            if hits:
                rows.add(tuple(sorted(hits)))
    for j,M in enumerate(sorted(rows),1):
        for q in M:
            occ[q].append(j)
    cover(occ)
    print('b',b,'radius',r,'rows',len(rows),'UNSAT')


def stars(N):
    def shift(x,i,j):
        return tuple(a-(q==i)+(q==j) for q,a in enumerate(x))
    occ = {x:[] for x in points(N)}
    top = 0
    for x in occ:
        for i,j,k,l in permutations(E):
            if i>j or not(x[i] and x[j]):
                continue
            top += 1
            for y in [x,shift(x,i,j),shift(x,j,i),shift(x,i,k),shift(x,j,l)]:
                occ[y].append(top)
    cover(occ)
    print('N',N,'points',len(occ),'star options',top,'UNSAT')


if __name__=='__main__':
    corner(2)
    corner(3)
    stars(7)
