from verify import *
from math import gcd
def walls(code=1112,w=36,tag='p'):
    t=Pattern(code);t.test()
    H=[Wall(t,i,Path(__file__).resolve().parent/'cert'/('%s%d_%d_%d.sol'%(tag,code,i,w)),w) for i in range(4)]
    return t,H
class Edge:
    def __init__(self,t,H,i,j,w):
        self.T=t;self.H=H
        self.i=i;self.j=j;self.w=w
        self.k,self.l=[a for a in range(4) if a not in (i,j)]
        self.g=gcd(t.w[self.k]-t.w[self.l],t.p)
        self.a=t.w[i]-t.w[self.k];self.b=t.w[j]-t.w[self.k]
        self.z=t.p//self.g
        self.cells=w*w*self.z
        self.reach=max(abs(x) for d in t.D for x in d)
    def state(self,h,r,c):return (c-self.a*h-self.b*r)%self.g
    def phase(self,h,r,z,u):return ((self.a*h+self.b*r+u)%self.g)+z*self.g
    def pos(self,h,r,c):return (h*self.w+r)*self.z+c//self.g
    def outlet(self,h,r,c,g):
        d=self.T.D[g]
        if max(h,h+d[self.i])>=self.w:return self.H[self.j].selected(r,c,g)
        assert max(r,r+d[self.j])>=self.w
        return self.H[self.i].selected(h,c,g)
    def places(self,u,border=False):
        for h in range(self.w):
            for r in range(self.w):
                if border and max(h,r)<self.w-self.reach:continue
                for z in range(self.z):yield h,r,self.phase(h,r,z,u)
    def line(self,h,r,c):
        t=self.T;w=self.w;mask=0;adj=[]
        for g,d in enumerate(t.D):
            a,b=h+d[self.i],r+d[self.j]
            q=(c+t.dc[g])%t.p
            if max(a,b)>=w and min(a,b)>=0 and self.outlet(h,r,c,g):mask|=1<<A[g]
            adj.append(self.pos(a,b,q) if min(a,b)>=t.s and max(a,b)<w else -1)
            a,b=h-d[self.i],r-d[self.j]
            q=(c-t.dc[g])%t.p
            if max(a,b)>=w and min(a,b)>=0 and self.outlet(a,b,q,g):mask|=1<<(3+B[g])
        fixed=int(mask>=8) if mask else (0 if min(h,r)<t.s else -1)
        init=self.H[self.i].isB(h,c) if h<=r else self.H[self.j].isB(r,c)
        return h,r,c,-1,fixed,int(init),mask,*adj
    def deficit(self,u):
        F=0
        for h,r,c in self.places(u,True):
            m=self.line(h,r,c)[6];F+=(m&7).bit_count()-(m>>3).bit_count()
        return self.cells*3-F
    def write(self,u):
        print(*(k for g in range(24) for k in (A[g],3+B[g])))
        for h,r,c in self.places(u):print(*self.line(h,r,c))
def checks(w):
    t,H=walls()
    for i,j in combinations(range(4),2):
        e=Edge(t,H,i,j,w);f=[e.deficit(u)%11 for u in range(e.g)]
        print(i,j,e.g,e.k,t.w[e.k],f,'sum',sum(f)%11,flush=True)
if __name__=='__main__':
    if len(sys.argv)==2:checks(int(sys.argv[1]))
    else:
        i,j,w,u=map(int,sys.argv[1:]);Edge(*walls(tag="r"),i,j,w).write(u)
