"""SAT on part of a matching graph. Outer slots can remain unmatched."""
from itertools import combinations
from pysat.solvers import Solver
import sys, time
from boards import D

def load(fn):
    f=open(fn)
    next(f)
    v=[tuple(map(int,line.split())) for line in f]
    fixed=[x[4] for x in v]
    init=[x[5] if x[4]<0 else x[4] for x in v]
    mask=[x[6] for x in v]
    adj=[[] for _ in range(len(v)*11)]
    for i,x in enumerate(v):
        for (_,_,a,b),j in zip(D,x[7:]):
            if j<0 or (mask[i]>>a)&1 or (mask[j]>>(3+b))&1:continue
            p=11*i+a;q=11*j+3+b
            adj[p].append(q);adj[q].append(p)
    return [x[:4] for x in v],fixed,init,mask,adj

def solve(data,active,required,solver='cd19',limit=10000,freeze=True):
    pts,fixed,init,mask,adj=data
    fixed=fixed.copy()
    if freeze:
        for i in range(len(fixed)):
            if not active(i):fixed[i]=init[i]
    edges={}
    clauses=[]
    for i,v in enumerate(fixed):
        if v>=0:clauses.append([(i+1)*(2*v-1)])
    n=len(fixed)
    for p,out in enumerate(adj):
        i,k=divmod(p,11)
        if mask[i]>>k&1 or fixed[i]==(k<3):continue
        row=[(i+1)*(1 if k<3 else -1)]
        for q in out:
            j,l=divmod(q,11)
            if fixed[j]==(l<3):continue
            if not required(i) and not required(j):continue
            row.append(edges.setdefault((p,q) if k<3 else (q,p),n+len(edges)+1))
        if required(i):clauses.append(row)
        for a,b in combinations(row,2):clauses.append([-a,-b])
    with Solver(name=solver,bootstrap_with=clauses) as sl:
        sl.set_phases([i+1 if ty else -i-1 for i,ty in enumerate(init)])
        sl.conf_budget(limit)
        t=time.time()
        res=sl.solve_limited()
        print(n,len(edges),len(clauses),res,sl.accum_stats()['conflicts'],round(time.time()-t,3),flush=True)
        if not res:return None
        m=sl.get_model()
        ty=[int(i>0) for i in m[:n]]
        return ''.join('.' if t else '???' for t in ty)
if __name__=='__main__':
    file=sys.argv[1];data=load(file)
    for k in map(int,sys.argv[2:]):
        r=abs(k)
        active=lambda i:max(data[0][i][:2])<r
        req=lambda i:max(data[0][i][:2])<r-(0 if k<0 else 7)
        print(k,end=' ',flush=True)
        res=solve(data,active,req,limit=15000)
        if res:open(file+'.s'+str(k),'w').write(res)
