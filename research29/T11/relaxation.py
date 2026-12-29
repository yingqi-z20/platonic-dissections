"""Symmetrized linear relaxation of a single layer (exploratory)."""
from itertools import combinations,permutations
from corner import moves
from collections import Counter
from scipy.sparse import coo_array
from scipy.optimize import linprog
import numpy as np,sys,time

def sorted_pts(N):
    for a in range(N//4+1):
        for b in range(a,(N-a)//3+1):
            for c in range(b,(N-a-b)//2+1):
                yield a,b,c,N-a-b-c

P=list(permutations(range(4)))
def parity(p):return sum(i>j for i,j in combinations(p,2))%2

def setup(N,s,z):
    rows={}; cols={}
    data=[];ii=[];jj=[]; ids=[]
    def ins(key,row):
        ii.append(rows.setdefault(row,len(rows)))
        jj.append(cols.setdefault(key,len(cols)))
        data.append(1)
    v=(-2*s-z,s,s,z)
    for x in sorted_pts(N):
        for k in range(3): ins(x, (x,k))
        for k in range(8): ins(('A',x),(x,k+3))
        ins(x,(x,11));ins(('A',x),(x,11))
        ids.append(cols[x])
        for p in P:
            y=tuple(x[j] for j in p)
            u=tuple(a+b for a,b in zip(y,v))
            if min(u)>=s: ins(('m',y),(x,p[p.index(0)^2]-1))
        if min(x)>=s:
            for p in P:
                y=tuple(x[j]-d for j,d in zip(p,v))
                if min(y)>=0:ins(('m',y),(x,3+2*p[1]+parity(p)))
    M=coo_array((np.array(data,dtype=float),(np.array(ii,dtype=np.int32),np.array(jj,dtype=np.int32))),shape=(len(rows),len(cols))).tocsr()
    return ids,rows,cols,M
def run(N,s,z):
    t=time.time()
    ids,rows,cols,M=setup(N,s,z)
    res=linprog(np.zeros(len(cols)),A_eq=M,b_eq=np.ones(len(rows)),method="highs",options={'threads':1,'time_limit':60})
    print(N,len(rows),len(cols),res.message,'time',round(time.time()-t,2),flush=True)
    if res.success:
        a=Counter()
        for i in ids:a[round(res.x[i],1)]+=1
        print(a,flush=True)

if __name__=='__main__':
    s,z=map(int,sys.argv[1:3])
    for n in map(int,sys.argv[3:]):run(n,s,z)
