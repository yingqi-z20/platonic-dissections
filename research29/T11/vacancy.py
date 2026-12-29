"""Probe a finite deformation of a wall or a bulk type pattern using alternating paths."""
from boards import *
from functools import lru_cache
from collections import defaultdict
from random import Random
import random
slots=[[g for g,(_,_,a,b) in enumerate(D) if a==l or b+3==l] for l in range(11)]
def move(x,g,sign):
    d=D[g][0]
    return tuple(y+sign*t for y,t in zip(x,d))
def c(x):
    return (x[1]+2*x[2]+3*x[3])%11

class Wall:
    def __init__(self,axis):
        self.i=axis
    def ty(self,x):
        if self.i>=0:return w.is_b(self.i,x[self.i],c(x))
        return c(x)<3
    def match(self,x,k):
        for g in slots[k]:
            d,t,a,b=D[g];y=move(x,g,-1)
            if (w.selected(walls,self.i,y[self.i],c(y),g) if self.i>=0 else g in w.BULK.get(c(y),())):
                return y,a
        raise AssertionError((x,k))
    def assess(self,changes,length=500,show=False):
        root=set()
        for x in changes:
            if self.ty(x):
                root.update((x,k) for k in range(3))
                root.update(self.match(x,k) for k in range(3,11) if self.match(x,k)[0] not in changes)
        # Path through the usual matching toward infinity, for each newly free A slot
        failures=[]
        for start in sorted(root):
            q=[start]
            seen=set(q)
            for x,k in q:
                for g in slots[k]:
                    d,t,a,b=D[g]
                    y=move(x,g,1)
                    if self.i>=0 and y[self.i]<0:continue
                    if not self.ty(y) or y in changes:continue
                    r=self.match(y,3+b)
                    if r not in seen:
                        seen.add(r);q.append(r)
                if len(q)>length:break
            if len(q)<=length:failures.append(q)
        if show:
            print('fail sizes',list(map(len,failures)),flush=True)
            for v in failures:print(' ',v[:3])
        return failures

if __name__=='__main__':
    for axis,vals in [(0,[(11,2),(18,1),(21,1)]),(1,[(7,0),(7,3),(9,3)])]:
        for h,r in vals:
            wall=Wall(axis)
            x=[0]*4;x[axis]=h
            k=axis^1
            x[k]=((r-c(x))*pow(k,-1,11))%11 if k else 0
            if not k:x[2]=((r-c(x))*6)%11
            print(axis,h,r,x)
            wall.assess({tuple(x)},show=True)
