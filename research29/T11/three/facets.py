"""Narrow the positive parameter cone. Stored sites still use original formal coordinates."""
from halo import *
from functools import lru_cache
import os
class Facets(Halo):
    def __init__(self,data,rays=None,**options):
        self.shift=options.get('shift',False)
        super().__init__(data)
        self.bound=3*self.h+1
        self.cone=tuple(rays) if rays else tuple(tuple(int(i==j) for i in range(self.k)) for j in range(self.k))
        Q=self.H[2]
        q,=[i for i in range(4) if len({G[g][i] for g in Q})==1]
        self.q=q
        self.mins=[tuple(self.enc([r[2][q]-r[2][t] for r in self.rays]) for t in g[1:]) for g in G]
        self.rules=sorted(set((t,tuple(D),self.mins[g]) for g,D in enumerate(self.D) for t in D))
    @lru_cache(5000)
    def signs(self,x):
        a=self.decode(x)
        r=[sum(i*j for i,j in zip(a,R)) for R in self.cone]
        return min(r)>=0,max(r)>0 or min(r)==0
    def ok(self,y,m,how):
        if not how(y):return False
        return not self.shift or how(tuple(a-b for a,b in zip(y,m)))
    def cross(self,x,use,accept):
        for a,D,m in self.rules:
            y=tuple(u-v for u,v in zip(x,a))
            if not self.ok(y,m,use):continue
            for d in D:
                z=add(y,d)
                if accept(z):yield z
    def small(self,m,kind,limit=7000):
        keep={self.zero};front=keep
        use=self.strong if kind in (0,1) else self.possible
        ok=self.sure if kind==0 else self.strong if kind==2 else self.possible
        for step in range(m):
            q=set()
            for x in sorted(front):
                for z in self.cross(x,use,ok):q.add(z)
                if len(q)>limit:break
            if len(keep|q)>limit:break
            front=q-keep;keep.update(front)
            if not front:break
        return tuple(sorted(keep))
    def candidate(self,y,g):
        return self.possible(y) and (not self.shift or self.possible(tuple(a-b for a,b in zip(y,self.mins[g]))))
def probe(i,line,cone,extra='',modes=((0,6),(1,5),(2,4),(3,4)),lim=4400):
    h=Facets(parse(line),cone,shift=True)
    prev=set()
    for kind,m in modes:
        t=time.time();u=h.small(m,kind,lim)
        if u in prev:continue
        prev.add(u)
        print(i,extra,kind,m,len(u),end=' ',flush=True)
        core=h.get(u,True,6000)
        print(len(core or []),round(time.time()-t,2),flush=True)
        if core:
            for j in range(2):
                c=h.get(core,True)
                if not c or len(c)>=len(core):break
                core=c
            Path(f'tmp/p{i}{extra}.tpl').write_text(repr(core))
            return True
    return False
if __name__=='__main__':
    f=open('tmp/o443').readlines()
    for i in map(int,sys.argv[1:]):
        if i==645:
            for name,U in [('lo',[(1,0),(1,1)]),('hi',[(1,1),(0,1)]),('nr',[(1,2),(0,1)]),('sm',[(1,0),(2,1)])]:
                probe(i,f[i],U,name,((0,6),(1,5),(2,5),(3,4),(1,6)),5100)
        else:probe(i,f[i],None,'',((0,4),(1,4),(2,3),(3,3),(0,6)),5500)
