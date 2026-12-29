"""Measure candidate lower bounds obtained from the uniform second moment."""
from elastic import read,apply,I
from sample import records
from itertools import product
from functools import cache
from math import gcd
import numpy as np


@cache
def data(g):
    A=read()[g]
    fr=[F for F in product((1,),(-1,1),(-1,1))if len({tuple(apply(I[t],F))for t in A[2]})==1]
    assert len(fr)==1
    f=np.array(fr[0],float)
    h=np.array([(i,j,k)for i,j,k in product(range(-4,5),repeat=3) if gcd(i,j,k)==1 and (i,j,k)>(0,0,0)])
    H=np.stack([np.outer(v,v)for v in h])
    tr=H.trace(axis1=1,axis2=2)
    M=[]
    for group in A:
        Z=0
        for a in group:
            U=np.array([apply(I[a],v) for v in np.eye(3)]).T
            Z=Z+U.T@H@U
        M.append(Z)
    M=np.stack(M,axis=1)
    P=M.sum(axis=1)
    q=np.linalg.det(P)>0.1
    M,P,h,tr=[v[q]for v in (M,P,h,tr)]
    D=1.3*tr-0.05*np.linalg.det(P)**(1/3.)
    V=np.linalg.inv(P)
    return f,M,V,D,h


def evalr(g,r):
    f,M,Y,b,u=data(g)
    X=-np.array(r,dtype=float).reshape(3,3)
    Z=(M@X[None,:,:,None]).sum(axis=1)
    x=(Y@Z)[:,:,0]
    h=Y@f
    x+=h*((X[2]@f-x@f)/(h@f))[:,None]
    v=x[:,None,:]-X[None,:,:]
    h=((M@v[:,:,:,None])[:,:,:,0]*v).sum(axis=(1,2))
    R=2*np.sqrt(np.maximum(0,h)/b)
    best=int(R.argmax())
    high=max(max(1.1*sum(abs(w)),1.3*(sum(abs(w))-min(abs(w))))for w in (X[1],X[2],X[1]-X[2]))
    high=max(high,2*(f@X[2]))
    return round(R[best]/high,3),tuple(map(int,u[best])),round(R[best],2),high

if __name__=='__main__':
    for i,R,S in records(open('b514.out')):
        r=tuple(map(sum,zip(*R)))
        print(i,evalr(S[0],r))
