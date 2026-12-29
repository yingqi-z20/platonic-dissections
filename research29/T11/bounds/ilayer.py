"""Look for a small contradictory core in a single fixed integer layer."""
from formula import *
from pysat.solvers import Solver
from random import Random
import time
def D(N):
    for i in range(N+1):
        for j in range(N-i+1):
            for k in range(N-i-j+1):
                yield i,j,k,N-i-j-k
def layer(N,U):
    moves0=[(tuple((2*i+j)//4 for i,j in d),a,b-3) for a,b,d in moves()]
    Y={x for x in U if min(x)>=2}
    Y.update(y for x in U for d,a,b in moves0 if min(y:=tuple(u+t for u,t in zip(x,d)))>=2)
    B={y:i+1 for i,y in enumerate(sorted(Y))}
    A=defaultdict(list)
    cls=[];top=len(B)
    def pair(row):
        for a,b in combinations(row,2):cls.append([-a,-b])
    for y,i in B.items():
        h=[[-i] for _ in range(8)]
        for d,a,b in moves0:
            x=tuple(c-r for c,r in zip(y,d))
            if min(x)<0:continue
            top+=1;A[x,a].append(top);h[b].append(top)
            if x in B:cls.append([-B[x],-top])
        for row in h:cls.append(row);pair(row)
    for row in A.values():pair(row)
    for i,x in enumerate(U):
        for p in range(3):cls.append([-top-1-i]+A[x,p]+([B[x]] if x in B else []))
    return cls,top
def shrinkcore(N,budget=24000,sl='cd19'):
    U=sorted(D(N));rng=Random(N)
    t=time.time()
    for j in range(6):
        cls,n=layer(N,U)
        with Solver(name=sl,bootstrap_with=cls) as s:
            act=list(range(n+1,n+len(U)+1))
            s.conf_budget(budget)
            res=s.solve_limited(assumptions=act)
            print(N,j,len(U),n,res,s.accum_stats()['conflicts'],round(time.time()-t,2),flush=True)
            if res is not False:return
            act=list(s.get_core())
            print('core',len(act),flush=True)
            if len(act)<500 and j>0:
                rng.shuffle(act)
                for i in act[:]:
                    if i not in act:continue
                    s.conf_budget(100)
                    if s.solve_limited(assumptions=[k for k in act if k!=i]) is False:act=list(s.get_core())
            W=sorted(U[k-n-1] for k in act)
            Path(f'tmp/int{N}.txt').write_text(''.join(' '.join(map(str,x))+'\n' for x in W))
            if W==U:return
            U=W
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):shrinkcore(n)
