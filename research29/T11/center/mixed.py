from column import *
def countvars(ids,cls,act,k):
    """Prefix constraints: if at least b have occurred by index j, T(j,b) must be true."""
    def key(x):
        if x not in ids:ids[x]=len(ids)+1
        return ids[x]
    for j,v in enumerate(act):
        for b in range(1,min(j+1,k+1)+1):
            q=key(('cnt',j,b))
            if b<=j:cls.append([-key(('cnt',j-1,b)),q])
            cls.append([-v,q]+([-key(('cnt',j-1,b-1))] if b>1 else []))
        if k<=j:cls.append([-key(('cnt',j,k+1))])
    return cls
def test(radius,eps,limit,fmt=0):
    i,c,act=columns(radius,eps,-1,1)
    rev={v:k for k,v in i.items()}
    for k in act:
        _,u,n=rev[k]
        if fmt==1 and min(u)>0:c.append([k]);act=[j for j in act if j!=k]
        if fmt==2 and sum(u)==0:c.append([k]);act=[j for j in act if j!=k]
        if fmt==3 and sum(u)<3:c.append([k]);act=[j for j in act if j!=k]
        if fmt==4 and sum(u)==3:c.append([k]);act=[j for j in act if j!=k]
    return i,countvars(i,c,act,limit),act
if __name__=='__main__':
    from pysat.solvers import Solver
    for r,t,f in [(3,1,0),(3,1,1),(3,1,2),(3,1,3),(3,1,4),(4,1,0),(4,1,1)]:
        for k in range(1,11):
            i,c,act=test(r,t,k,f)
            rev={v:z for z,v in i.items()}
            with Solver(name='cd19',bootstrap_with=c) as q:
                q.conf_budget(20000);s=q.solve_limited()
                print(r,t,f,k,len(i),s,q.accum_stats()['conflicts'],flush=True)
                if s:
                    print([rev[v] for v in q.get_model()if v in act],flush=True);break
                if s is None:break
