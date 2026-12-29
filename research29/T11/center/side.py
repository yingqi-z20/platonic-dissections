"""Try sign restrictions on the two reflection planes of the eight-element group."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from corner import moves,plus
from itertools import permutations,combinations
from pysat.solvers import Solver
from collections import defaultdict
def strong(s,z,m,flag=1,points=None,infty=False,tie=()):
    if points is None:points=sorted((i,j,k) for i in range(m+1) for j in range(m+1-i) for k in range(m+1-i-j))
    mv=list(moves(s,z))
    G=list(permutations(range(4)))
    def legal(x,h):
        g=G[h]
        a=(1000000,)+x
        dif=lambda i,j:a[g.index(i)]-a[g.index(j)]
        def sign(i,j):
            u,v=g.index(i),g.index(j)
            if not infty and (u==0 or v==0):
                if 17*s+2*(z-s)-sum(x)<=x[(u or v)-1]:return 0
            if a[u]==a[v] and tie:return tie[u]-tie[v]
            return dif(i,j)
        L=sign(0,2);R=sign(1,3)
        if flag==1:return L>=0
        if flag==2:return L*R>=0
        if flag>=4:return not ((L*(-1 if flag&1 else 1)<0) and (R*(-1 if flag&2 else 1)<0))
        return True
    Y={x for x in points if min(x)>=s}
    Y.update(y for x in points for h,(d,a,b) in enumerate(mv) if min(y:=plus(x,d,1))>=s and legal(x,h))
    bvar={x:i+1 for i,x in enumerate(sorted(Y))};top=len(bvar)
    rows=defaultdict(list)
    for y,p in bvar.items():
        target=[[-p] for _ in range(8)]
        for h,(d,a,b) in enumerate(mv):
            x=plus(y,d,-1)
            if min(x)<0 or not legal(x,h):continue
            top+=1;rows[x,a].append(top);target[b].append(top)
            if x in bvar:yield [-top,-bvar[x]]
        for row in target:
            yield row
            for a,b in combinations(row,2):yield [-a,-b]
    for row in rows.values():
        for a,b in combinations(row,2):yield [-a,-b]
    for x in points:
        for p in range(3):yield rows[x,p]+([bvar[x]] if x in bvar else [])
if __name__=='__main__':
    for s,z in [(2,3),(3,4),(3,5),(4,5),(4,7),(5,6),(5,9)]:
        for flag in [1,4,6]:
            for m in [s,2*s,4*s,6*s]:
                with Solver(name='cd19',bootstrap_with=strong(s,z,m,flag)) as q:
                    q.conf_budget(3000);b=q.solve_limited()
                    print(s,z,flag,m,b,q.accum_stats()['conflicts'],flush=True)
                    if not b:break
