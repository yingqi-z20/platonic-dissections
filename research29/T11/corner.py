"""Finite necessary tests near a corner, with free outer coordinates."""
from itertools import combinations, permutations, product
import sys, time


def moves(s, z):
    v = (-2*s-z,s,s,z)
    for g in permutations(range(4)):
        d=tuple(v[i] for i in g[1:])
        a=g.index(g[0]^2)-1
        b=2*g.index(1)+sum(x>y for x,y in combinations(g,2))%2
        yield d,a,b


def plus(x,d,sign):
    return tuple(u+sign*v for u,v in zip(x,d))


def formula(s, z, m, mode):
    L=3*s+z
    if mode=='forced':
        U={x for x in product(range(L), repeat=3) if min(x)<s}
        V=set()
    else:
        U={x for x in product(range(m+1),repeat=3) if mode=='cube' or sum(x)<=m}
        V={x for x in U if min(x)>=s}
    edges=list(moves(s,z))
    V.update(y for x in U for d,a,b in edges if min(y:=plus(x,d,1))>=s)
    active={x:i+1 for i,x in enumerate(sorted(V))}
    top=len(active)
    slots={}
    for y,i in active.items():
        targets=[[-i] for b in range(8)]
        for d,a,b in edges:
            x=plus(y,d,-1)
            if min(x)<0: continue
            top+=1
            slots.setdefault((x,a),[]).append(top)
            targets[b].append(top)
            if x in active:
                yield [-top,-active[x]]
        for row in targets:
            yield row
            for a,b in combinations(row,2):
                yield [-a,-b]
    for r in slots.values():
        for a,b in combinations(r,2): yield [-a,-b]
    for x in sorted(U):
        for a in range(3):
            yield slots.get((x,a),[])+([active[x]] if x in active else [])


def test(s,z,m,mode='simplex',solver='cd19',limit=10000):
    from pysat.solvers import Solver
    t=time.time()
    with Solver(name=solver,bootstrap_with=formula(s,z,m,mode)) as sl:
        setup=time.time()-t
        sl.conf_budget(limit)
        res=sl.solve_limited()
        print(s,z,m,mode,sl.nof_vars(),sl.nof_clauses(),res,
            sl.accum_stats()['conflicts'],round(setup,3),round(time.time()-t,3),flush=True)
        return res

if __name__=='__main__':
    s,z=map(int,sys.argv[1:3])
    for m in map(int,sys.argv[3:]):
        if test(s,z,abs(m),'forced' if m==0 else 'simplex' if m>0 else 'cube') is False: break
