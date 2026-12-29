"""Symmetry-restricted exact cover, for quickly checking new layers."""
from itertools import permutations,combinations
from pathlib import Path
from time import monotonic
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from boards import tetra_pts,D
from pysat.solvers import Solver
G=list(permutations(range(4)))
def even(g):return sum(a>b for a,b in combinations(g,2))%2==0
def mul(p,g):return tuple(p[i] for i in g)
def group(h):
    if h=='a4':return [g for g in G if even(g)]
    if h=='v4':return [g for g in G if even(g) and mul(g,g)==G[0]]
    if h=='c3':return [g for g in G if even(g) and g[0]==0]
    if h=='c4':return [tuple((i+j)%4 for i in range(4)) for j in range(4)]
    if h=='c2':return [G[0],(2,3,0,1)]
    if h=='id':return [G[0]]
    raise ValueError(h)

class Trial:
    def __init__(self,n,kind):
        self.n=n;self.H=H=group(kind)
        assert G[0] in H and all(mul(p,q) in H for p in H for q in H)
        self.cs=[min(G.index(mul(g,p)) for p in H) for g in G]
        self.ix=[tuple(g.index(k) for k in range(4)) for g in G]
        self.var={}
    def id(self,k,x):
        return self.var.setdefault((k,x),len(self.var)+1)
    def eid(self,g,x):
        i,j,k,l=self.ix[g]
        return self.id(self.cs[g],(x[i],x[j],x[k],x[l]))
    def constraints(self):
        H=self.H
        for x in tetra_pts(self.n):
            if any((x[i],x[j],x[k],x[l])<x for i,j,k,l in H):continue
            b=self.id(-1,x)
            allowed=min(x)>=2
            if not allowed:yield [-b]
            A=[[b] for _ in range(3)]
            B=[[-b] for _ in range(8)] if allowed else []
            for g,(d,_,a,c) in enumerate(D):
                if x[self.ix[g][0]]>=9:A[a].append(self.eid(g,x))
                if allowed and x[self.ix[g][3]]>=3:
                    B[c].append(self.eid(g,tuple(i-j for i,j in zip(x,d))))
            for h in A+B:
                yield h
                for i,j in combinations(h,2):yield [-i,-j]
    def save(self,s,kind):
        yep=set(s.get_model())
        with open('tmp/layers/%s_%d.ans'%(kind,self.n),'w') as f:
            for x in tetra_pts(self.n):
                labels=[g for g in range(24) if x[self.ix[g][0]]>=9 and self.eid(g,x) in yep]
                assert len(labels) in (0,3)
                f.write((''.join(chr(65+g) for g in labels) or '.')+'\n')
def run(n,kind,limit,sl='cd19'):
    t=monotonic()
    z=Trial(n,kind)
    with Solver(name=sl,bootstrap_with=z.constraints()) as s:
        print(kind,n,s.nof_vars(),s.nof_clauses(),flush=True,end=' ')
        s.conf_budget(limit);r=s.solve_limited()
        print(r,s.accum_stats()['conflicts'],round(monotonic()-t,2),flush=True)
        if r:z.save(s,kind)
if __name__=='__main__':
    h,k,sl,*ns=sys.argv[1:]
    for n in ns:run(int(n),h,int(k),sl)
