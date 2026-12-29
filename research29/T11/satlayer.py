from itertools import permutations,combinations
from pysat.solvers import Solver
from boards import tetra_pts,D
import time,sys
def rules(n):
    X={x:j+1 for j,x in enumerate(tetra_pts(n))}
    node=len(X)
    A={x:[[k],[k],[k]] for x,k in X.items()}
    for y,k in X.items():
        if min(y)<2:
            yield [-k]
            continue
        B=[[-k] for _ in range(8)]
        for d,dc,a,b in D:
            x=tuple(a-t for a,t in zip(y,d))
            if min(x)<0:continue
            node+=1
            A[x][a].append(node);B[b].append(node)
        for row in B:
            yield row
            for i,j in combinations(row,2):yield [-i,-j]
    for rows in A.values():
        for row in rows:
            yield row
            for i,j in combinations(row,2):yield [-i,-j]
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):
        t=time.time()
        with Solver(name='cd19',bootstrap_with=rules(n),with_proof=True) as s:
            s.conf_budget(6000)
            res=s.solve_limited()
            print(n,res,s.accum_stats(),round(time.time()-t,3),flush=True)
            if res is False:
                proof=s.get_proof()
                print(len(proof),flush=True)
                with open('tmp/sat'+str(n)+'.rup','w') as f:
                    for line in proof:print(line,file=f)
