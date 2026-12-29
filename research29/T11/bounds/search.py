"""Search formally translated test orbits. Verification uses check.py only."""
from check import *
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix,hstack,vstack
from itertools import combinations_with_replacement
from math import lcm
import warnings,time
warnings.filterwarnings('ignore',message='Unrecognized options')
Ds=tuple(moves())
d0=Ds[0][2]
def forbid(x,ends,side):
    return any(all(hi+a*s+b*l<=4*s*side for s,l,lo,hi in ends) for a,b in x)
def shift(x,sign):
    return tuple((a+sign*u,b+sign*v) for (a,b),(u,v) in zip(x,d0))
def pts(ends,K,r,A=0):
    out=set()
    for k in range(4):
        # first coordinate mu=(4*u-A), u congruent to k mod 4.
        afloor=min(((-lo-4*K*l+r*l)//s+A)//4 for s,l,lo,hi in ends)-3
        abot=afloor+(k-afloor)%4
        pp=[]
        for a in range(abot,A-3*abot+1,4):
            for b in range(-K,K+1):
                if all(lo+(4*a-A)*s+(4*b-r)*l>0 for s,l,lo,hi in ends):
                    pp.append((4*a-A,4*b-r))
        S=set(pp)
        for x,y,z in combinations_with_replacement(pp,3):
            w=tuple(-sum(j) for j in zip(x,y,z))
            if w in S and w>=z:out.add((x,y,z,w))
    return sorted(out)
def dual(ends,K,r,fn,A=0,limit=25,method='highs',support=None,tryprimal=False):
    t=time.time()
    L=pts(ends,K,r,A) if support is None else support
    if not L:return 0
    cols={};ix=[];jx=[]
    def ins(i,j):
        ix.append(i);jx.append(cols.setdefault(j,len(cols)))
    for k,x in enumerate(L):
        n=12*k
        for j in range(3):ins(n+j,('b',x))
        for j in range(8):ins(n+j+3,('a',x))
        ins(n+11,('b',x));ins(n+11,('a',x))
        perm={}
        F=forbid(x,ends,1)
        for p in G:
            y=tuple(x[j] for j in p)
            if y not in perm:
                perm[y]=(not forbid(shift(y,1),ends,1),None if F or forbid(shift(y,-1),ends,0) else shift(y,-1))
            inc,orig=perm[y]
            if inc:ins(n+p[p.index(0)^2]-1,('e',y))
            if orig is not None:ins(n+3+2*p[1]+parity(p),('e',orig))
    m=12*len(L)
    M=coo_matrix((np.ones(len(ix)),(ix,jx)),shape=(m,len(cols))).tocsr()
    if tryprimal:
        res=linprog(np.zeros(len(cols)),A_eq=M,b_eq=np.ones(m),method=method,options={'threads':1,'time_limit':limit})
        print('direct',res.status,len(L),round(time.time()-t,2),fn,flush=True)
        if res.success or res.status!=2:return 0
    J=vstack((-M.T,np.ones((1,m)))).tocsr()
    res=linprog(np.ones(2*m),A_ub=hstack((J,-J)),b_ub=np.r_[np.zeros(len(cols)),-1],method=method,options={'threads':1,'time_limit':limit})
    print('r',r,'A',A,'K',K,'sites',len(L),'cols',len(cols),'code',res.status,'L1',res.fun,'sec',round(time.time()-t,2),fn,flush=True)
    if not res.success:return 0
    v=res.x[:m]-res.x[m:]
    a=[Q(float(x)).limit_denominator(400000) for x in v]
    h=lcm(*(x.denominator for x in a))
    if h.bit_length()<48:
        b=np.array([int(h*x) for x in a],dtype=np.int64)
        if min(M.T@b)<0 or b.sum()>=0:h=2**50
    if h.bit_length()>=48:
        b=np.ceil(v*1e9+.01).astype(np.int64)
    assert (M.T@b).min()>=0 and sum(b)<0
    out=[]
    for i,x in enumerate(L):
        c=list(map(int,b[12*i:12*i+11]))
        if any(c):out.append(' '.join(map(str,[*sum(x,()),*c])))
    Path(fn).write_text(''.join(y+'\n' for y in out))
    test(fn,ends)
    return len(out)
def at(t,n):return [(t.denominator*n.denominator,t.numerator*n.denominator,n.numerator*t.denominator-1,n.numerator*t.denominator)]*2
if __name__=='__main__':
    for arg in sys.argv[1:]:
        t,n,K,r=map(Q,arg.split(','))
        D=at(t,n);dual(D,int(K),int(r),'tmp/mx'+arg.replace('/','_')+'.txt')
