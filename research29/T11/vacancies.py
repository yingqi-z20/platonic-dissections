from vacancy import *
from itertools import combinations
def variants(i):
    cc=defaultdict(list)
    w0=Wall(i)
    for h in range(w.WIDTH[i]):
        for t in range(11):
            if not w.is_b(i,h,t):continue
            x=[0]*4;x[i]=h
            x[2]=((t-c(x))*6)%11
            x[3]=-sum(x)
            x[2]=(3*(-h)+i*h-t)%11;x[3]=-x[2]-h
            x=tuple(x)
            assert c(x)==t
            losses=w0.assess({x},length=60)
            def one(ss):
                return set([z for z,l in ss]+[y for z,l in ss for g in slots[l] if (y:=move(z,g,1))[i]>=2 and not w0.ty(y)])
            if not losses: print('free',x);continue
            sites=set.intersection(*[one(ss) for ss in losses])
            if sites:print(i,h,t,len(losses),len(sites))
            for z in sites:
                r=tuple(a-b for a,b in zip(x,z))
                cc[z[i],c(z)].append(r)
    return cc
if __name__=='__main__':
    for i in [0,1]:
        cc=variants(i)
        for k,rs in cc.items():
            if len(rs)>=2:print(i,k,rs)

class Assess(Wall):
    def m0(self,p):
        x,k=p
        if k>=3:return self.match(x,k)
        for g in slots[k]:
            d,t,a,b=D[g]
            if w.selected(walls,self.i,x[self.i],c(x),g):return move(x,g,1),3+b
        raise AssertionError(p)
    def assess2(self,changes,limit=200):
        mat={};holes={0:set(),1:set()}
        for x in changes:
            b=self.ty(x)
            for k in range(11):
                p=x,k
                if (k>=3)==b:
                    r=self.m0(p)
                    if r[0] not in changes:
                        holes[1-b].add(r);mat[r]=None
                else:
                    holes[1-b].add(p);mat[p]=None
        def augment(p,cap,act=True):
            q=[p];prev={p:None}
            side=p[1]>=3
            for a in q:
                x,k=a
                for g in slots[k]:
                    d,t,u,v=D[g]
                    y=move(x,g,-1 if side else 1)
                    if y[self.i]<0 or (self.ty(y)^(y in changes))==side:continue
                    b=(y,u if side else v+3)
                    n=mat[b] if b in mat else self.m0(b)
                    if n is None and act:
                        holes[side].remove(p);holes[1-side].remove(b)
                        while a is not None:
                            mat[a]=b;mat[b]=a
                            if prev[a] is None:break
                            a,b=prev[a]
                        return []
                    elif n is not None and n not in prev:
                        prev[n]=(a,b)
                        q.append(n)
                if len(q)>cap:return None
            return q
        for cap in [8,50,limit]:
            for p in sorted(holes[1]):
                if not holes[0]:break
                augment(p,cap)
        return [[r for p in sorted(holes[b]) if (r:=augment(p,limit,False))] for b in range(2)]
