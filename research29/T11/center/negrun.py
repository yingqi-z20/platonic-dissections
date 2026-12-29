from negative import *
from pysat.solvers import Solver
from random import Random
from pathlib import Path
import time,sys

def general(t,K,n,thin):
    pool=set()
    for a in range(-K,6+K):
        for b in range(-K,K+1):
            x=t.coord(a,b)
            if min(x)>=0 and all(v<=5*s for v,s in zip(x,t.s)):pool.add(x)
    return sorted((a,b,c) for a,b,c in product(pool,repeat=3) if
        all(x+y+z<=n*s for x,y,z,s in zip(a,b,c,t.s))
        and (not thin or (0,0) in (a,b,c)))
def shrink(t,P,solver='cd19',budget=3000,seed=79):
    rng=Random(seed);P=sorted(set(P))
    for step in range(6):
        n,cls,nb=t.formula(P)
        for j,r in enumerate(cls[-3*len(P):]):r.append(-n-1-j//3)
        with Solver(name=solver,bootstrap_with=cls) as q:
            q.conf_budget(budget)
            r=q.solve_limited(assumptions=list(range(n+1,n+1+len(P))))
            if step==0:print(t.lo,t.hi,len(P),n,r,q.accum_stats()['conflicts'],flush=True)
            if r is not False:return None if not step else P
            core=q.get_core()
            if len(core)<350:
                for z in range(2):
                    rng.shuffle(core)
                    for i in core[:]:
                        if i not in core:continue
                        q.conf_budget(125)
                        if q.solve_limited(assumptions=[j for j in core if i!=j]) is False:core=q.get_core()
            W=sorted(P[i-n-1] for i in core)
            if W==P:return P
            P=W
    return P
def save(t,P,folder='tmp/layers'):
    stem=str(t.lo).replace('/','_')+'-'+str(t.hi).replace('/','_')
    fn=Path(folder)/('neg'+stem+'.dat')
    if fn.exists() and len(fn.read_text().splitlines())<=len(P)+1:return
    with fn.open('w') as out:
        print(t.lo,t.hi,file=out)
        for x in P:print(*sum(x,()),file=out)
if __name__=='__main__':
    for flag in sys.argv[1:]:
        t=Test(*flag.split(','))
        for k,n,thin in [(1,7,True),(2,7,True),(2,7,False),(3,9,True),(4,10,True)]:
            P=general(t,k,n,thin)
            if len(P)>22000:continue
            W=shrink(t,P)
            if W:
                save(t,W)
                print('found',len(W),flush=True);break
