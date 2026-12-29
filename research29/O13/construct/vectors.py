from itertools import product
from math import gcd
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'certificate'))
from geometry import *
def norm(v):return sum(map(abs,v))
def prim(v,w):return gcd(*v,*w,sum(v)//2,sum(w)//2)==1
def rot(h,x):return tuple((1 if i>0 else -1)*x[abs(i)-1]for i in G[h])
def inward(t):
    return [(-x,y,z)for x in range(1,t+1)for y in range(-t,t+1)for z in range(-t,t+1)if abs(y)+abs(z)<=x and x+abs(y)+abs(z)<=t and (x+y+z)%2==0]
def trial(t,n):
    V=inward(t)
    for a,b,c in V:
        if b<c or c<0:continue
        v=(a,b,c)
        K=[h for h in range(48) if G[h][0]==1 and rot(h,v)==v]
        for w in V:
            d=lin(v,w,-1)
            if w==v or norm(d)>t or not prim(v,w):continue
            if any(rot(h,w)>w for h in K):continue
            if n and max(norm(v),norm(w),norm(d))<=n:continue
            yield (zero,v,w)
def full(n):
    for A,B,C in tables(n):
        if len({ev(g,1)for g in A})==6:yield A,B,C
if __name__=='__main__':
    t,n,*sh=map(int,sys.argv[1:])
    T=list(trial(t,n))
    T.sort(key=lambda p:(max(norm(p[1]),norm(p[2]),norm(lin(p[2],p[1],-1))),max(map(abs,sum(p,())))))
    job('trial',full(tuple(sh or [6,4,3])),((p,)for p in T),4)
