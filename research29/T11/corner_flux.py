"""Imbalance of a three-wall patch. An edge crossing the patch cut uses the other two walls."""
import numpy as np
from edgecheck import *
from itertools import combinations
import contextlib,io

def patches(K=108):
    with contextlib.redirect_stdout(io.StringIO()):walls()
    for e in edges():
        i,j=e.i,e.j
        assert K>=max(e.a,e.b)+7
        # For each g, the selected outgoing starts and phases in a quadrant
        # x_i,x_j below the cut. A negative normal step may start outside.
        yield i,j,e

def cut(K):
    result=np.zeros((4,11),dtype=int)
    for i,j,e in patches(K):
        r,s=[k for k in range(4) if k!=i and k!=j]
        inside=np.zeros((K+7,K+7,11),dtype=np.int32)
        for x in range(e.a):
            for y in range(e.b):
                for c in range(11):
                    row=e.row(x,y,c)
                    if row!='.':
                        for l in row:
                            if l!='-':inside[x,y,c]|=1<<(ord(l)-65)
        X,Y,C=np.indices(inside.shape)
        for g,(d,dc,a,b) in enumerate(D):
            u=X+d[i];v=Y+d[j]
            wi=np.array([[w.selected(walls(),i,x,c,g) for c in range(11)] for x in range(K+7)],dtype=bool)
            wj=np.array([[w.selected(walls(),j,y,c,g) for c in range(11)] for y in range(K+7)],dtype=bool)
            chosen=np.where(np.maximum(X,u)>=e.a,wj[Y,C],np.where(np.maximum(Y,v)>=e.b,wi[X,C],((inside>>g)&1)>0))&(u>=0)&(v>=0)
            for k,t in [(r,s),(s,r)]:
                # Corner at vertex k. Attribute crossing of the cube to
                # the least crossed coordinate t.
                if d[t]>0:
                    keep=chosen&(X<K)&(Y<K)
                    if i<t:keep&=u<K
                    if j<t:keep&=v<K
                else:
                    keep=chosen&(u<K)&(v<K)
                    if i<t:keep&=X<K
                    if j<t:keep&=Y<K
                offsets=(C[keep]-(i-k)*X[keep]-(j-k)*Y[keep])%11
                hist=np.bincount(offsets,minlength=11)
                for h in range(min(K,K-d[t]),max(K,K-d[t])):
                    result[k]+=np.roll(hist,-(t-k)*h)*(1 if d[t]>0 else -1)
    print('cut',K,'out - in')
    print(result)
    rem=(3*K**3-result)%11
    print('mod11',rem,sep='\n')
    for N in [-1,-2,-3]:
        print('N',N,'possibilities',[(q,[int(rem[k,(q+k*N)%11]) for k in range(4)]) for q in range(11)])
        assert all(sum(rem[k,(q+k*N)%11] for k in range(4))%11==0 for q in range(11))
    return result
if __name__=='__main__':cut(108)
