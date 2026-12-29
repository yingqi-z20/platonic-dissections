"""SAT relaxation on site types, cutting off small Hall obstructions."""
import sys,time
from pysat.solvers import Solver
from partial import load
def solve(data,active,limit=50000):
    pts,fixed,init,mask,adj=data
    fixed=fixed.copy()
    for i in range(len(fixed)):
        if not active(i):fixed[i]=init[i]
    sl=Solver(name='cd19')
    for i,v in enumerate(fixed):
        if v>=0:sl.add_clause([(i+1)*(2*v-1)])
    n=len(fixed)
    for p,out in enumerate(adj):
        i,k=divmod(p,11)
        if mask[i]>>k&1 or fixed[i]==(k<3):continue
        row=[i+1]+[q//11+1 for q in out]
        sl.add_clause(row if k<3 else [-j for j in row])
    sl.set_phases([i+1 if ty else -i-1 for i,ty in enumerate(init)])
    sl.conf_budget(limit)
    t=time.time()
    res=sl.solve_limited()
    print(n,sl.nof_clauses(),res,sl.accum_stats()['conflicts'],round(time.time()-t,3),end=' ',flush=True)
    if not res:return None
    m=sl.get_model()
    ty=[int(i>0) for i in m[:n]]
    print(sum(ty),sum(a!=b for a,b in zip(ty,init)),flush=True)
    return ''.join('.' if t else '???' for t in ty)
if __name__=='__main__':
    file=sys.argv[1];data=load(file)
    for k in map(int,sys.argv[2:]):
        r=abs(k)
        active=lambda i:max(data[0][i][:2])<r
        print(k,end=' ',flush=True)
        res=solve(data,active,limit=15000)
        if res:open(file+'.c'+str(k),'w').write(res)
        else:print()
