"""Quotient relaxation using a local even cardinality cut at each center."""
from dualtest import *
from itertools import product
from scipy.sparse import vstack
def centers(N,s,z):
    d=z-s;L=4*s+d
    for u in sorted_pts(N-L+2*d):
        arcs=[]
        for j,l in combinations(range(4),2):
            if min(u[j],u[l])<d:continue
            for i in range(4):
                if i in (j,l):continue
                k=6-j-l-i
                arcs.append((('m',(u[i]+L,u[l]-d,u[k],u[j]-d)),
                             ('m',(u[i]+L,u[j]-d,u[k],u[l]-d))))
        if arcs:yield u,arcs
def test(N,s=2,z=3,rep=12):
    start=time.time()
    ids,rows,cols,M=setup(N,s,z)
    centers0=list(centers(N,s,z))
    E=np.array([(cols[k],cols[h]) for u,arcs in centers0 for k,h in arcs])
    cuts=[];rhs=[]
    for passes in range(rep):
        T=coo_array(np.array(cuts)) if cuts else None
        res=linprog(np.zeros(len(cols)),A_eq=M,b_eq=np.ones(len(rows)),A_ub=T,b_ub=np.array(rhs) if cuts else None,method='highs',options={'threads':1,'time_limit':40})
        print(N,passes,len(cuts),round(time.time()-start,2),res.message,flush=True)
        if not res.success:return
        xx=res.x
        edge=xx[E].sum(axis=1)
        top=0;initial=len(cuts)
        for u,arcs in centers0:
            n=len(arcs)
            x=edge[top:top+n];e=E[top:top+n];top+=n
            v=x>0.5
            if v.sum()%2==0:
                i=np.argmin(np.abs(x-.5));v[i]=not v[i]
            err=np.abs(x-v).sum()
            if err>1-1e-7:continue
            a=np.zeros(len(cols))
            for d,b in zip(e,v):
                for j in d:a[j]+=1 if b else -1
            cuts.append(a);rhs.append(int(v.sum())-1)
        print('new',len(cuts)-initial,'active sites',sum(xx[j]>1e-6 for j in ids),'partial',sum(1e-6<xx[j]<1-1e-6 for j in ids),flush=True)
        if len(cuts)==initial:break
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):test(n)
