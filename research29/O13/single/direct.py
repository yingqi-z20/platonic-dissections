"""Local projections for the unique H-symmetric arrangement after stage 22."""
from measured import *
from audit22 import audit22
from contextlib import redirect_stdout
from io import StringIO

def setup():
    A,B,C,H,n,b,c=info(7825)
    assert set(C)<=set(A)<=set(H)
    anti=tuple(g for g in H if g not in A)
    sa=next(g for g in A if g not in C)
    one=right(C,anti[0])
    two=right(C,P[sa][anti[0]])
    assert set(anti)==set(one+two)
    U=right(B,I[B[0]])
    T=[]
    for x in H:
        if x not in U and not any(x in S for S in T):T.append(right(U,x))
    assert len(T)==2
    def mult(i,j,L):return tuple((i,j,g)for g in L)
    def opposite(i):
        return ((mult(i,0,anti),),(mult(i,2,one),mult(i,2,two)))
    yield ((mult(2,2,tuple(g for g in A if g not in C)),),)
    for d in T:yield ((mult(1,1,right(left(I[B[0]],d),B[0])),),)
    yield opposite(2)
    yield opposite(0)
RULES=tuple(setup())
def rigid(v,g):
    return tuple(v[abs(i)-1]*(1 if i>0 else -1)for i in G[I[g]])
def check(V,W,depth=4,ratio=None,limit=100000):
    T=((0,0,0),V,W)
    v=[dot(face(i),V)for i in range(4)]
    w=[dot(face(i),W)for i in range(4)]
    M=max(*v,*w)
    N2=round(ratio*M)if ratio else 3*w[1]
    delta=min(w[0]-v[0],2*w[2]-v[2])
    low=[w[0],w[1],2*w[2],v[3]+delta]
    D=[(k+1,*face(k))for k in range(4)]
    def coord(k,g):
        s=1 if g>0 else -1
        return s*face(k)[abs(g)-1]
    @cache
    def legal(e,y):
        for k in range(4):
            t=dot(face(k),y)
            if coord(k,e)>0:
                if t>0 or t<=low[k]-N2:return False
            else:
                if t<low[k]or t>=N2:return False
        return True
    def move(e,y,X):
        i,j,h=X
        return ev(h,e),add(T[j],rigid(add(y,T[i],-1),h))
    calls=0
    @cache
    def good(e,y,d):
        nonlocal calls
        if not legal(e,y):return False
        if not d:return True
        calls+=1
        if calls>limit:raise OverflowError
        for req in RULES:
            if not any(all(any(good(*move(e,y,x),d-1)for x in block)for block in alt)for alt in req):return False
        return True
    try:a=good(1,T[0],depth)
    except OverflowError:a=None
    return a,calls
def trials(L):
    for i,R,[s],W in L:
        r=arithmetic(R,sample(W))
        v,w=tuple(tuple(int(round(-x*100000))for x in r[j:j+3])for j in (3,6))
        yield i,v,w
if __name__=='__main__':
    with redirect_stdout(StringIO()):L=audit22()
    for i,v,w in trials(L):
        Z=[]
        for d in range(1,10):
            z,n=check(v,w,d,limit=12000)
            Z.append((z,n))
            if not z:break
        print(i,len(Z),Z[-1],flush=True)
