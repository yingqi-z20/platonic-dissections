from param import key
from frontier import *
from math import gcd
from functools import lru_cache

def one(l,rays):
    D=data(l,rays)
    u,a,w=key(l)
    if (u+(a,)).count(0)==1:D=D[:2]+(tuple(t*2 for t in D[2]),)
    return D

def quick(line,rays,cap=800):
    d=one(line,rays)
    g=Grid(d)
    for mode in ['base',7,(0,1),(1,1)]:
        u=g.sites(mode,550)
        if z:=prove(d,u,2,cap):return z,mode
    f=Front(d)
    if core:=f.solve(700,cap,0):
        if z:=prove(d,core,2,cap*3):return z,'on'
    return None,'fail'
e0=(1,0);e1=(0,1);eq=(1,1)
if __name__=='__main__':
    cases=open('tmp/degree1.list').readlines()
    for i in map(int,sys.argv[1:]):
        r=cases[i]
        for pair in [(e0,e1),(e0,eq),(eq,e1),(eq,)]:
            t=time.time();z,m=quick(r,pair)
            print(i,pair,m,len(z[0]) if z else '-',round(time.time()-t,2),flush=True)
            if z and pair==(e0,e1):break
