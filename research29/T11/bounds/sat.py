from formula import *
from math import lcm
from pysat.solvers import Solver
import time
def run(ends,K,r,budget=1500,solver='cd19',tr=None):
    t=time.time()
    L=reps(ends,K,r) if tr is None else tr
    n,cls,nU,nB=formula(ends,L)
    f=time.time()
    with Solver(name=solver,bootstrap_with=cls) as s:
        s.conf_budget(budget)
        value=s.solve_limited()
        print('test',ends[0],'K',K,'r',r,'U',nU,'B',nB,'v',n,'cl',len(cls),'res',value,'c',s.accum_stats()['conflicts'],'sec',round(f-t,2),round(time.time()-t,2),flush=True)
    return value
def box(t,n,hi):
    base=lcm(n.denominator,t.denominator,hi.denominator)
    return (base,int(t*base),int(n*base),int(hi*base))
if __name__=='__main__':
    k=int(sys.argv[1]);budget=int(sys.argv[2])
    for z in sys.argv[3:]:
        t=Q(z)
        n=max(17+2*t,min(16+5*t,20-3*t))
        done=False
        for r in (2,1,0,-1):
            terms=sorted(set(4*i+(r-4*j)*t for j in range(-k-1,k+2) for i in range(-k,2*k+9) if n<4*i+(r-4*j)*t and 4*i+(r-4*j)*t<=n+3))
            if not terms:continue
            hi=terms[0]
            if run([box(t,n,hi)],k,r,budget) is False:done=True;break
        print(t,'excluded',done,flush=True)
