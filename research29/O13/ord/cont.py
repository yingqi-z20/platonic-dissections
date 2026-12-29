from test import *
from functools import cache
class Model:
    def __init__(self,R,n,clauses):
        self.n=n;self.cs=clauses
        self.k=len(R);self.T=self.next()
        self.cs.append([self.T])
        self.upper=[]
        for i,j in combinations((0,3,6),2):
            for g in product((1,-1),repeat=3):
                self.upper.append(tuple(sum((r[i+l]-r[j+l])*g[l]for l in range(3))for r in R))
        self.A={};self.B={};self.memo={}
    def next(self):
        self.n+=1
        return self.n
    def front(self,f):
        if max(f)<=0:return self.T
        if min(f)>=0:return -self.T
        z=gcd(*f)
        f=tuple(a//z for a in f)
        if f not in self.A:self.A[f]=self.next()
        return self.A[f]
    def rear(self,f):
        if any(all(x<=y for x,y in zip(f,u))for u in self.upper):return self.T
        if f not in self.B:self.B[f]=self.next()
        return self.B[f]
    def value(self,V):
        key=tuple(sorted(set(V)-{self.T}))
        if not key:return self.T
        if -self.T in key:return -self.T
        if len(key)==1:return key[0]
        if key not in self.memo:
            v=self.next();self.memo[key]=v
            self.cs.extend([[-v,x]for x in key]);self.cs.append([v]+[-x for x in key])
        return self.memo[key]
    def finish(self):
        if self.k==2:
            for f,x in self.B.items():
                for g,y in self.B.items():
                    if x==y:continue
                    c=self.front(lin(f,g,-1))
                    if c!=-self.T:self.cs.append([-c,-y,x])
            def order(a,b):return -F(a,b),b>0
            K=sorted(((order(a,b),x if b<0 else -x)for (a,b),x in self.A.items()))
            for (_,x),(_,y) in zip(K,K[1:]):self.cs.append([x,-y])
        else:
            for L in [self.A,self.B]:
                if len(L)>850:continue
                for f,x in L.items():
                    for g,y in L.items():
                        if x!=y and all(a<=b for a,b in zip(f,g)):self.cs.append([-y,x])
            for f,x in self.A.items():
                y=self.A.get(tuple(-a for a in f))
                if y:self.cs.append([x,y])

def enrich(rows,P,form,R,external):
    M=Model(R,*form)
    @cache
    def inside(q):
        V=[]
        for f in zip(*(wall(q[j:j+3])for j in range(0,len(q),3))):
            V.append(M.front(f));V.append(M.rear(tuple(-x for x in f)))
        return M.value(V)
    pts=set(P)
    ds={}
    for i in range(3):
        for h in range(48):
            def off(j):return tuple(x for r in R for x in act(I[h],lin(r[3*j:3*j+3],r[3*i:3*i+3],-1)))
            ds[i,h]=[off(j)for j in range(3)if i!=j]
    for q,row in zip(P,rows):
        absent=row[3][0]
        if absent:
            v=inside(q);M.cs.extend([[absent,v],[-absent,-v]])
        if external:
            for i,L in enumerate(row[:3]):
                for h,x in enumerate(L):
                    if x:
                        for d in ds[i,h]:
                            u=lin(q,d)
                            if u in pts:continue
                            v=inside(u)
                            if v!=M.T:M.cs.append([-x,v])
    M.finish()
    inside.cache_clear()
    return M.n,M.cs
if __name__=='__main__':
    d,c,cap,k=map(int,sys.argv[1:5]);t=time.monotonic()
    for i,(n,a,W,R) in enumerate(parse(sys.stdin)):
        if len(R)!=k:continue
        rows,P,form=build(a,R,d,c)
        form=enrich(rows,P,form,R,True)
        X=[test(rows,s,'cadical195',cap,form)for s in W]
        print(i,n,len(W),len(rows),X.count(True),X.count(None),round(time.monotonic()-t,2),file=sys.stderr,flush=True)
        V=[s for s,b in zip(W,X)if b is not False]
        if V:printone(n,a,V,R);sys.stdout.flush()
