from pathlib import Path
from itertools import product,combinations
from pysat.solvers import Solver
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'certificate'))
from geometry import G,P,I

def orientations(x):
    return [h for h in range(48) if x>>h&1]

def plus(v,u,k=1):
    return tuple(a+k*b for a,b in zip(v,u,strict=True))

def inverse_t(u):
    return tuple((1 if z>0 else -1) if abs(z)<3 else 0 for z in G[u])

def encode(A,B,d,side=0):
    def inside(q):
        x,y,z=q
        return -x>=abs(y)+abs(z) and (not side or x+y+z<0)
    nodes=[(-x,y,z) for x in range(d+1) for y,z in product(range(-x,x+1),repeat=2) if (x+y+z)%2==0 and inside((-x,y,z))]
    slots={}
    clauses=[]
    for q in nodes:
       for u in range(48):
          y=plus(q,inverse_t(u),-1)
          row=[]
          for t,keys in ((q,A),(y,B)):
              if not inside(t):continue
              for g in keys:
                 h=P[I[g]][u]
                 if any(not inside(plus(t,inverse_t(P[j][h])))for j in B):continue
                 row.append(slots.setdefault((t,h),len(slots)+1))
          clauses.append(row)
          for a,b in combinations(row,2):clauses.append([-a,-b])
    return len(nodes),len(slots),clauses

def verify(tmp):
    for b in (3,4):assert not (tmp/f'z{b}.out').stat().st_size
    rows=(tmp/'z2.out').read_text().splitlines()
    assert len(rows)==2
    for line in rows:
        n,x,a,b=map(int,line.split())
        A=orientations(a);B=orientations(b)
        assert len(A)==11 and len(B)==2 and a<1<<48 and b<1<<48
        for d,side in [(1,0),(2,0),(3,0),(3,1),(4,0),(5,0),(6,0),(6,1)]:
           p,l,cs=encode(A,B,d,side)
           answers=[]
           for name in ['cadical195','glucose4']:
              with Solver(name=name,bootstrap_with=cs)as t:
                 t.conf_budget(60000)
                 answers.append(t.solve_limited())
           print(n,d,side,p,l,len(cs),answers,flush=True)
           if answers==[False,False]:break
        else:raise RuntimeError(line)
if __name__=='__main__':
    if not __debug__:raise RuntimeError
    verify(D)
