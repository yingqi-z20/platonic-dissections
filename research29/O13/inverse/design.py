"""Search over both angular subsets and orbit labels for fixed shifts."""
import sys
from pathlib import Path
from time import monotonic
from collections import defaultdict
from itertools import product,combinations
from functools import cache
from pysat.solvers import Solver
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'multi'))
from family import G,P,I,groups,zero,bits,lin,act,shifts,A4

def by_name(a):
 if a==3:return tuple(range(48))
 if a==4:return A4()
 return [h for h in groups()if len(h)==24][a]

def degrees(H,T):
 return [w for w in product(*(range(len(H)//a+1)for a in T))if sum(x*a for x,a in zip(w,T))==len(H)]

def walls(q):
 x,y,z=q;return x+y+z,x+y-z,x-y+z,x-y-z
def cone(d,c):
 for j in range(d+1):
    for y in range(-j,j+1):
       a=j-abs(y)
       for z in range(-a,a+1,2):
          q=(-j,y,z)
          if c==0 or sum(q)<0:yield q
class Find:
 def __init__(self,H,T,backend='cadical195',fixed=()):
    self.s=Solver(name=backend)
    self.n=0
    self.H=H;self.T=T;self.m=len(T)
    self.D=degrees(H,T)
    self.one=self.var()
    self.emit(self.one)
    self.orientation(fixed)
    self.pre={}
    self.done=set()
 def var(self):
    self.n+=1;return self.n
 def emit(self,*l):
    self.s.add_clause(list(l))
 def amounts(self,seq,limit):
    # Unary encoding, index j means total >= j.
    yes=self.one;no=-yes
    a=[yes]+[no]*limit
    for t,x in enumerate(seq):
       v=a[:]
       for j in range(1,min(limit,t+1)+1):
          y=self.var();v[j]=y
          if a[j]!=no:self.emit(-a[j],y)
          if a[j-1]!=yes:self.emit(-a[j-1],-x,y);self.emit(-y,a[j],a[j-1])
          else:self.emit(-x,y)
          self.emit(-y,a[j],x)
       a=v
    return a
 def exact(self,seq,a):
    z=self.amounts(seq,a+1)
    self.emit(z[a]);self.emit(-z[a+1])
 def xor(self,x,y):
    z=self.var()
    self.emit(-x,-y,-z);self.emit(x,y,-z);self.emit(-x,y,z);self.emit(x,-y,z)
    return z
 def orientation(self,fixed):
    H=self.H;T=self.T
    self.A=A=[{g:self.var()for g in H}for i in T]
    for a,B in zip(T,A):self.exact(B.values(),a)
    self.emit(A[0][0])
    for i,F in enumerate(fixed):
        if F is not None:
           assert len(F)==T[i]
           for f in F:self.emit(A[i][f])
    # Axis permutations of odd multiplicity.
    B=[]
    for i in range(6):
       Z=-self.one
       for a in A:
          for g in H:
             if g//8==i:Z=self.xor(Z,a[g])
       B.append(Z)
    self.exact(B,3)
    # k = left^{-1}right. An occupied pair (i,h),(j,u) forbids k=h u^{-1}.
    D={}
    self.dif=D
    for i in range(self.m):
      for j in range(i,self.m):
        for k in H:
           if i==j and I[k]<k:continue
           v=self.var();D[i,j,k]=v;D[j,i,I[k]]=v
           for g in H:self.emit(-A[i][g],-A[j][P[g][k]],v)
 def labels(self,Q):
    for k,(i,h,x)in enumerate(Q):
       for j,u,y in Q[:k]:
          self.emit(-x,-y,-self.dif[i,j,P[h][I[u]]])
    counts=[self.amounts([x for j,h,x in Q if i==j],len(self.H)//a+1)for i,a in enumerate(self.T)]
    Z=[]
    for d in self.D:
       if any(C[y]==-self.one for C,y in zip(counts,d)):continue
       z=self.var();Z.append((z,d))
       for C,y in zip(counts,d):
          self.emit(-z,C[y]);self.emit(-z,-C[y+1])
    self.emit(*(z for z,d in Z))
    return Z
 def board(self,V,d,c=0,force=False):
    H=self.H
    assert d<=12 and all(sum(x)%2==0 for x in V)
    W=[{g:act(I[g],q)for g in H}for q in V]
    for q in cone(d,c):
       if (c,q) in self.done:continue
       self.done.add((c,q))
       Q=[]
       for i in range(self.m):
          for h in H:
             t=lin(q,W[i][h],-1)
             key=c,t,h
             if key not in self.pre:
                feasible=True
                for j in range(self.m):
                   r=lin(t,W[j][h])
                   if max(walls(r))>0 or c and sum(r)>=0:feasible=False;break
                self.pre[key]=self.var()if feasible else 0
             x=self.pre[key]
             if x:
                Q.append((i,h,x))
                if force and c==0 and q==zero:self.emit(x if i==0 and G[h][0]==1 else -x)
       z=self.labels(Q)
 def solve(self,cap):
    self.s.conf_budget(cap);return self.s.solve_limited()
 def get(self):
    M=set(self.s.get_model())
    return tuple(tuple(g for g,x in D.items()if x in M)for D in self.A)
 def block(self,S):
    self.emit(*(-self.A[i][h]for i,g in enumerate(S)for h in g))

def task(j,T,V,ds=(1,2,3,4),cap=50000,force=False,backend='cadical195',fixed=()):
 a=monotonic()
 F=Find(by_name(j),T,backend,fixed)
 for d in ds:
    F.board(V,abs(d),int(d<0),force=force)
    r=F.solve(cap)
    print(j,T,V,d,F.n,F.s.nof_clauses(),F.s.accum_stats()['conflicts'],r,round(monotonic()-a,2),flush=True)
    if r is False:break
    if r is True:print(*F.get(),flush=True)
 F.s.delete()
if __name__=='__main__':
 j=int(sys.argv[1]);T=tuple(map(int,sys.argv[2]))
 for V in shifts(2,2):
    task(j,T,V,ds=(1,2,3,-3,4,5),cap=25000,force=False)
