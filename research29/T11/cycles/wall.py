"""Explore a finite correction of one wall at period 33."""
from model import *
from pysat.solvers import Solver
from time import monotonic
import sys
def patch(t,i,w,limit,solver='cd19',prefer=0):
    P=t.p;n=w*P;fixed=n+1;nodes=fixed
    start=monotonic()
    def id(h,c):return h*P+c+1
    rows=[[[id(h,c) if j<3 else -id(h,c)] for j in range(11)] for h in range(w) for c in range(P)]
    clauses=[[fixed]];ei={};phases=[]
    for h in range(w):
        for c in range(P):
            u=id(h,c);r=rows[u-1]
            if h<t.s:clauses.append([-u])
            if prefer:phases.append(u if c in t.C else -u)
            for g,d in enumerate(t.D):
                v=h+d[i];j=(c+t.dc[g])%P
                if v>=w:
                    if g in t.chosen[c]:r[A[g]].append(fixed)
                elif v>=t.s:
                    nodes+=1;r[A[g]].append(nodes)
                    rows[id(v,j)-1][3+B[g]].append(nodes)
                    ei[nodes]=(h,c,g)
                    if prefer>1:phases.append(nodes if g in t.chosen[c] else -nodes)
                if h-d[i]>=w and g in t.chosen[(c-t.dc[g])%P]:r[3+B[g]].append(fixed)
    def formula():
        yield from clauses
        for r in rows:
            for a in r:
                yield a
                for u,v in combinations(a,2):yield [-u,-v]
    with Solver(name=solver,bootstrap_with=formula()) as s:
        s.conf_budget(limit)
        if phases:s.set_phases(phases)
        z=s.solve_limited()
        print(t.code,i,w,z,s.accum_stats()['conflicts'],round(monotonic()-start,3),flush=True)
        if z:
            ans=set(s.get_model())
            path=Path('tmp/layers')/('w_%s_%d_%d'%(t.code,i,w))
            path.write_text(''.join('%d %d %d\n'%e for k,e in ei.items() if k in ans))
        return z
if __name__=='__main__':
    name,axes,L,solver,pref,*ws=sys.argv[1:]
    t=Pattern(name);print(t.test(),flush=True)
    for i in map(int,axes):
        for w in map(int,ws):
            if patch(t,i,w,int(L),solver,int(pref)):break
