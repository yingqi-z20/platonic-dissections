from column import *
from pysat.solvers import Solver
def trial(k,t,flag,safety=0):
    ids,c,r=columns(k,t,0,1)
    # Make all arms at i !=0 independent.
    for a in r:c.append([a])
    for key,a in ids.items():
        if key[0]!='g':continue
        _,u,i,j,p,l=key
        if not i or j:continue
        if l and p and (((u[l-1],l)<(u[p-1],p))==flag):c.append([-a])
    with Solver(name='cd19',bootstrap_with=c) as s:
        s.conf_budget(16000);v=s.solve_limited()
        print(k,t,flag,len(ids),v,s.accum_stats()['conflicts'],flush=True)
        return v
if __name__=='__main__':
    for f in [True,False]:
        for t in (1,0):
            for k in (3,4,6,8,10,15,20):
                if not trial(k,t,f):break
