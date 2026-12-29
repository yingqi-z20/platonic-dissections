"""Floating point suggestions for site multiplicities, verified afterwards with integer flows."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from relaxation import setup
from scipy.optimize import linprog
from scipy.sparse import coo_matrix,bmat,csc_matrix,vstack
import numpy as np
def solve(n,s=2,z=3):
    ids,rows,cols,M=setup(n,s,z)
    a,b=M.shape
    eligible=lambda y:min(y)>=s and sum(i>=z for i in y)>1
    d=(-2*s-z,s,s,z)
    edges=[i for (k,i) in cols.items() if len(k)==2 and k[0]=='m' and eligible(tuple(x+y for x,y in zip(k[1],d)))]
    E=coo_matrix(([1.0]*len(edges),(list(range(len(edges))),edges)),shape=(len(edges),b)).tocsc()
    goal=np.zeros(b+1)
    for case in ('maximin','minimax','flat'):
        if case=='flat':E=coo_matrix(([1.0]*len(ids),(list(range(len(ids))),ids)),shape=(len(ids),b)).tocsc()
        sign=1 if case!='maximin' else -1
        goal[-1]=sign
        A=bmat([[M,csc_matrix((a,1))]],format='csc')
        B=bmat([[E*sign,-np.ones((E.shape[0],1))*sign]],format='csc')
        res=linprog(goal,A_ub=B,b_ub=np.zeros(B.shape[0]),A_eq=A,b_eq=np.ones(a),method='highs',options={'threads':1,'time_limit':40})
        print(n,case,res.message,res.fun,flush=True)
        if not res.success:continue
        with open('tmp/multi/%d_%d_%d.%s'%(s,z,n,case),'w') as f:
            for x in cols:
                if len(x)==4:print(*x,res.x[cols[x]],file=f)
if __name__=='__main__':
    for n in sys.argv[1:]:solve(int(n))
