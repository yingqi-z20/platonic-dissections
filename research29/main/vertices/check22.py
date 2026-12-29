"""The exceptional T22 table. Local witnesses and two bounded exclusions."""
from collections import defaultdict,Counter
from itertools import permutations,combinations
import json
from pathlib import Path
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver

E = tuple(range(4))
G = tuple(permutations(E))
R = (0,1,2,3)
PERIOD = [
    (6,0,2,1),(6,0,3,1),(0,3,0,2),(0,3,1,2),
    (0,1,2,3),(0,2,3,1),(6,0,1,3),(3,1,2,3),
    (6,1,0,3),(3,3,1,2),(3,1,0,2),(3,1,3,2)
]


def points(N,n=4):
    if n==1:
        yield (N,)
        return
    for i in range(N+1):
        for x in points(N-i,n-1):
            yield (i,*x)


def child(y,i):
    return tuple(z+(j==i) for j,z in enumerate(y))


def check(test,why):
    if not test:
        raise ValueError(why)


def local():
    used = Counter()
    for a,k,j,l in PERIOD:
        check(a in (0,3,6) and len({k,j,l})==3,'periodic row')
        b = (a-R[k]+R[j])%11
        z = (a-R[k]+R[l])%11
        used.update([(a,0,j),(b,1,j^k),(z,1,j^k)])
    want = {(a,0,j) for a in (0,3,6) for j in E}
    want.update((b,1,c) for b in range(11) if b not in (0,3,6) for c in (1,2,3))
    check(used==Counter(want),'periodic assignment')
    print('PASS periodic table, 11 residues, 36 slots')

    frag = json.loads(Path(__file__).with_name('fragment22.json').read_text())
    C = defaultdict(list)
    for y,p in frag:
        check(len(y)==4 and min(y)>=0 and sum(y)==5 and sorted(p)==list(E),'position')
        k,j,l,q = p
        C[child(y,k)].append((0,j))
        for v in (j,l):
            C[child(y,v)].append((1,k^j))
    check(len(C)==44 and all(sorted(V) in ([(0,i) for i in E],[(1,c) for c in (1,2,3)])
                              for V in C.values()),'finite fragment')
    print('PASS isolated 44-site table in D6, 12 A, 32 B, 48 triangles',flush=True)


def exclude(N,fragment=False):
    V = list(points(N))
    occ = {(x,s,u):[] for x in V for s in (0,1) for u in (E if s==0 else (1,2,3))}
    top = len(V)*(2 if fragment else 1)
    for y in points(N-1):
        z = [child(y,i) for i in E]
        for k,j,l,q in G:
            top += 1
            occ[z[k],0,j].append(top)
            occ[z[j],1,j^k].append(top)
            occ[z[l],1,j^k].append(top)
    with Solver('cadical195') as sat:
        if fragment:
            # Leave any number of points outside the fragment.
            sat.add_clause([2*len(V)])   # Ne0 must be type B
        for i,x in enumerate(V,1):
            if fragment:
                sat.add_clause([1-2*i,-2*i])
            for s in (0,1):
                active = (2*i-1+s if fragment else (i if s==0 else -i))
                for u in (E if s==0 else (1,2,3)):
                    L = occ[x,s,u]+[-active]
                    sat.add_clause(L)
                    for a,b in combinations(L,2):
                        sat.add_clause([-a,-b])
        if fragment:
            sat.append_formula(CardEnc.atmost(
                lits=list(range(1,2*len(V),2)),bound=12,top_id=top,
                encoding=EncType.seqcounter).clauses)
        check(sat.solve() is False,('unexpected solution',N,fragment))
        print('PASS UNSAT',N,'apex fragment with at most 12 A' if fragment else 'full layer',
              len(V),'positions',flush=True)


if __name__=='__main__':
    local()
    exclude(8)
    exclude(24,True)
