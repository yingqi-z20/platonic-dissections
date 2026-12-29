"""Necessary zero displacement of a periodic matching adjoining all four walls."""
from quality import *
import numpy as np
from scipy.optimize import linprog
import warnings
warnings.filterwarnings('ignore',message='Unrecognized options')
def flux(line,integer=True):
    s,z,p,a,b,f,m,da,db=map(int,line.split())
    v=(-2*s-z,s,s,z);L,R=graph(line)
    ids={v:i for i,v in enumerate(L)}
    out={v:i+len(ids) for i,v in enumerate(R)}
    M=np.zeros((len(L)*2+4,m),dtype=float);col=[]
    for h,J in L.items():
        for r in J:
            g,=[i for i in range(24) if A[i]==h[1] and B[i]==r[1]]
            M[ids[h],len(col)]=M[out[r],len(col)]=1
            M[-4:,len(col)]=[v[i] for i in G[g]]
            col.append((h[0],g))
    rhs=np.array([1.]*(len(M)-4)+[0.]*4)
    res=linprog(np.zeros(m),A_eq=M,b_eq=rhs,options={'threads':1},method='highs',integrality=int(integer))
    return M,col,res
if __name__=='__main__':
    for p in [11,33]:
        for l in Path(f'tmp/layers/full{p}').read_text().splitlines():
            q=quality(l)
            if not q or p==33 and q[0]<60:continue
            for b in (False,True):
                mat,col,r=flux(l,b)
                print(l,b,r.success,aslist([c for c,a in zip(col,r.x) if a>.999]) if r.success else '')
                if not r.success:break
