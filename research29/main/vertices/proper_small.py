"""Proper vertex placements on the full layers, using direct incidence."""
from itertools import combinations, combinations_with_replacement, permutations
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

E = tuple(range(4))
G = [g for g in permutations(E) if sum(a>b for a,b in combinations(g,2))%2 == 0]
INDEX = {g:i for i,g in enumerate(G)}


def points(n,r=4):
    if r == 1:
        yield (n,)
    else:
        for a in range(n+1):
            for p in points(n-a,r-1):
                yield (a,*p)


def small(d,n):
    m = sum(d)
    cap = 48//m
    with Solver('cadical195') as sat:
        top = 48

        def new():
            nonlocal top
            top += 1
            return top

        def A(i,g):
            return 1+i*12+INDEX[g]

        def card(L,count,upper=False):
            nonlocal top
            build = CardEnc.atmost if upper else CardEnc.equals
            cnf = build(L,count,top_id=top,encoding=EncType.seqcounter)
            top = max(top,cnf.nv)
            sat.append_formula(cnf.clauses)

        for i,v in enumerate(d):
            card([A(i,g) for g in G],v)
        sat.add_clause([A(next(i for i in E if d[i]), E)])
        for N in range(n-3,n):
            slots = {(x,g):[] for x in points(N) for g in G}
            for y in points(N-1):
                choice = [new() for g in G]
                card(choice,cap,upper=True)
                if N == 1:
                    sat.add_clause([choice[0]])
                for bit,g in zip(choice,G):
                    for i,v in enumerate(d):
                        if not v:
                            continue
                        x = tuple(u+(g[j]==i) for j,u in enumerate(y))
                        for p in G:
                            a = A(i,p)
                            hit = new()
                            sat.add_clause([-hit,a])
                            sat.add_clause([-hit,bit])
                            sat.add_clause([hit,-a,-bit])
                            slots[x,tuple(p[h] for h in g)].append(hit)
            for incoming in slots.values():
                card(incoming,1)
        return sat.solve()


def eight():
    tests = 0
    for d in combinations_with_replacement(range(7),4):
        if sum(d) == 8:
            tests += 1
            if small(d,4):
                raise RuntimeError(('8, n=4, solution',d))
    print('T8 proper n=4',tests,'size vectors, no solution',flush=True)


if __name__=='__main__':
    eight()
