"""Consider compact local changes to the interior classification."""
from vacancy import *
from itertools import combinations
w0=Wall(-1)
def add(x,d):return tuple(a+b for a,b in zip(x,d))
def neg(x):return tuple(-a for a in x)
def requirements(x,cuts=True):
    assert c(x)<3
    raw=forms[c(x)]
    return [set(add(x,y) for y in row) for row in raw]
def options(q):
    return {z for x,k in q for z in (x,*(move(x,g,1) for g in slots[k])) if c(z)>=3}
forms={}
for t in range(3):
    x=(-t,t,0,0)
    lost=w0.assess({x},length=60)
    forms[t]=[set(add(neg(x),y) for y in options(q)) for q in lost]
if __name__=='__main__':
    for t in range(3):
        x=(-t,t,0,0)
        w=requirements(x)
        print(t,[len(r) for r in w],len(set.intersection(*w)))
        for q in w:print(' ',sorted(q))

from vacancies import Assess
class Bulk(Assess):
    def m0(self,p):
        x,k=p
        if k>=3:return self.match(x,k)
        for g in w.BULK[c(x)]:
            d,t,a,b=D[g]
            if a==k:return move(x,g,1),3+b
        raise AssertionError(p)
bulk=Bulk(-1)
def evaluate(changes,l=100):
    # Move into positive half-space for Assess.assess2.
    return bulk.assess2({tuple(y+110 for y in x) for x in changes},l)
def explore(amount,output=None):
    seen=set()
    ct=[0]*6
    def normal(Z):
        return min(tuple(sorted(add(add(x,neg(y)),(-c(y),c(y),0,0)) for x in Z)) for y in Z)
    @lru_cache(maxsize=20000)
    def close(z):
        out=set()
        for i,S in forms.items():
            for r in S:
                for x in r:
                    y=add(z,neg(x))
                    if c(y)==i:out.add(y)
        return out
    @lru_cache(maxsize=20000)
    def needs(x):return requirements(x)
    def step(Z):
        key=normal(Z)
        if key in seen:return
        seen.add(key)
        prev=set.union(*[close(z) for z in Z])
        drops=set();future=defaultdict(int)
        for x in prev:
            missing=[row for row in needs(x) if not row&Z]
            if not missing:drops.add(x)
            elif len(Z)<amount:
                for y in set.intersection(*missing):future[y]+=1
        if len(drops)>len(Z):
            ct[0]+=1
            for R in combinations(drops,len(Z)+1):
                R=set(R);ct[1]+=1
                E=evaluate(R|Z,32)
                e=len(E[0])+len(E[1])
                if e==0:
                    E=evaluate(R|Z,600)
                    e=len(E[0])+len(E[1])
                    if e==0:
                        print('FOUND',R,Z,flush=True)
                        if output is None:return True
                        print(*[v for r in sorted(R)+sorted(Z) for v in r],file=output,flush=True)
                ct[min(5,1+e)]+=1
        if len(Z)==amount:return False
        for z,count in future.items():
            if len(Z)+1==amount and count+len(drops)<=amount:continue
            if step(Z|{z}):return True
    for h in range(3):
        x=(-h,h,0,0)
        for z in set.union(*requirements(x)):
            for w in set.intersection(*(r for r in requirements(x) if z not in r)):
                if step({z,w}):return True
        print('through',h,'seen',len(seen),ct,flush=True)
