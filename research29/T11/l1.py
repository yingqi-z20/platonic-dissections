from dualtest import *
from scipy.sparse import hstack,vstack
def sparse(n):
    _,rows,cols,M=setup(n,2,3)
    t=time.time()
    m=len(rows)
    J=vstack((-M.T,np.ones((1,m)))).tocsr()
    res=linprog(np.ones(2*m),A_ub=hstack((J,-J)),b_ub=np.r_[np.zeros(len(cols)),-1],method='highs',options={'threads':1,'time_limit':45})
    print(n,M.shape,res.success,res.fun,round(time.time()-t,2),flush=True)
    if res.success:
        v=res.x[:m]-res.x[m:]
        print('nonzero',sum(abs(v)>1e-8),'sum',sum(v),'max',max(v))
        from fractions import Fraction
        from math import lcm
        a=[Fraction(float(x)).limit_denominator(200000) for x in v]
        h=lcm(*(t.denominator for t in a))
        print('denom',h)
        if h.bit_length()<48:
            b=np.array([int(x*h) for x in a]);print('sum',sum(b),'negative',sum(M.T@b<0))
            if sum(M.T@b<0)==0 and sum(b)<0:
                with open(f'tmp/l1_{n}.txt','w') as f:
                    for (q,j),t in rows.items():
                        if b[t]:print(*q,j,b[t],file=f)
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):sparse(n)
