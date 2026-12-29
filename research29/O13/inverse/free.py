from design import *
from pysat.card import CardEnc, EncType
def axes(S):
 return [tuple((i+1==abs(x))*(1 if x>0 else -1)for i in range(3)) for x in S]
def shapes():
 return [(1,-1,2),(1,2,3),(1,-1,2,-2),(1,-1,2,3),(1,-1,2,-2,3),(1,-1,2,-2,3,-3)]
class Free(Find):
 def __init__(self,H,T,backend='cadical195',counts=None,canon=2,lock=False):
    self.s=Solver(name=backend)
    self.n=0;self.H=H;self.T=T;self.m=len(T)
    self.one=self.var();self.emit(self.one)
    self.pre={};self.done=set();self.look=0
    self.A=A=[{g:self.var()for g in H} for i in T]
    self.emit(A[0][0])
    for a in A:self.emit(*a.values())
    for i,t in enumerate(T):
        if counts:self.exact(A[i].values(),counts[i])
    if not counts:self.exact([x for a in A for x in a.values()],13)
    B=[]
    for i in range(6):
       z=-self.one
       for a in A:
          for g in H:
             if g//8==i:z=self.xor(z,a[g])
       B.append(z)
    self.exact(B,3)
    if canon:
        self.canonical(canon)
    if lock:
        for a in A:
            for g,h,f in product(H,repeat=3):
                if g>=f or h in (g,f):continue
                self.emit(-a[g],-a[h],-a[f],a[P[g][P[I[h]][f]]])
    self.dif={}
    for i in range(self.m):
      for j in range(i,self.m):
        for k in H:
           if i==j and I[k]<k:continue
           v=self.var();self.dif[i,j,k]=v;self.dif[j,i,I[k]]=v
           for g in H:self.emit(-A[i][g],-A[j][P[g][k]],v)
 def canonical(self,level):
    T=self.T;H=self.H;A=self.A
    V=axes(T)
    for h in range(48):
       perm=[act(h,d)for d in V]
       if set(perm)!=set(V):continue
       if h and level==1:continue
       keys=[V.index(p)for p in perm]
       for g in H:
          if not h and not g:continue
          if level<=2 and h and g:continue
          # The image is evaluated at (pi(i), g h u h^-1).
          pairs=[(A[i][u],A[k][P[g][P[h][P[u][I[h]]]]]) for i,k in enumerate(keys)for u in H]
          z=self.one
          for a,b in pairs:
             if a==b:continue
             self.emit(-z,a,-b)
             t=self.var();self.emit(-z,-a,-b,t);self.emit(-z,a,b,t);z=t
 def labels(self,Q):
    H=self.H;A=self.A
    for k,(i,h,x) in enumerate(Q):
       for j,u,y in Q[:k]:
          self.emit(-x,-y,-self.dif[i,j,P[h][I[u]]])
    for g in H:
       s=[]
       for i,h,x in Q:
          a=A[i][P[g][I[h]]]
          v=self.var()
          self.emit(-v,x);self.emit(-v,a);self.emit(-x,-a,v)
          s.append(v)
       self.emit(*s)
       if len(s)<=20:
          for x,y in combinations(s,2):self.emit(-x,-y)
       else:
          c=CardEnc.atmost(s,1,top_id=self.n,encoding=EncType.seqcounter)
          self.s.append_formula(c.clauses);self.n=c.nv
    self.look+=1
def run(j,k,cap=15000,depths=(0,1,2,-2,3,-3,4),canon=2):
 a=monotonic();T=shapes()[k]
 V=[lin(v,axes(T)[0],-1)for v in axes(T)]
 F=Free(by_name(j),T,canon=canon)
 for d in depths:
    F.board(V,abs(d),int(d<0))
    r=F.solve(cap)
    print(j,T,d,F.n,F.s.nof_clauses(),F.s.accum_stats()['conflicts'],r,round(monotonic()-a,2),flush=True)
    if r is False:break
    if r is True:print('SAT',*F.get(),flush=True)
 F.s.delete()
if __name__=='__main__':
 j=int(sys.argv[1])
 for k in (range(2,6) if len(sys.argv)==2 else map(int,sys.argv[2:])):
    run(j,k)
