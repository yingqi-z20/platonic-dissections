"""Exploratory grid test for arbitrary bounding boxes. No exclusions from floating point."""
from place import *
@lru_cache(None)
def grid(h):
    I=[];S=[];T=[];W=[]
    for x,q in pts(h):
        X=sorted(set(permutations(x)))
        I.extend([len(T)]*len(X));S+=X;T.append(x);W.append(q)
    return np.array(I),np.array(S),T,np.array(W)
def mats(h,w,t):
    I,X,T,W=grid(h)
    out=[]
    for a in shifts(w,t):
        ok=np.all((X>=a)&(X<=a+np.array(w)),axis=1)
        out.append(np.bincount(I[ok],minlength=len(T)))
    return np.array(out)
def test(h,w,verbose=True,pin=True):
    t=time()
    I,X,T,W=grid(h)
    u=h-w[0];v=h-sum(w[1:])
    a=mats(h,w,u);b=mats(h,w,v)
    corner=np.array([u,0,0,0])
    ok=np.all((X>=corner)&(X<=corner+np.array(w)),axis=1)
    pinned=np.bincount(I[ok],minlength=len(T))
    obj=np.r_[-W,0,0]
    mat=np.vstack((np.column_stack((a,-np.ones(len(a)),np.zeros(len(a)))),np.column_stack((b,np.zeros(len(b)),-np.ones(len(b))))))
    more=np.zeros((2,len(W)+2));more[:,-2:]=[[10,1],[4,7]]
    if pin:more[:,:-2]=4*pinned;more[:,-2]-=4
    res=linprog(obj,A_ub=np.vstack((mat,more)),b_ub=np.r_[np.zeros(len(mat)),11,11],method='highs',options={'threads':1})
    print('shape',h,w,'min',-res.fun if res.success else res.status,'sec',round(time()-t,3),flush=True)
    if res.success and verbose:
        print([(T[i],round(x,4)) for i,x in enumerate(res.x[:-2]) if x>1e-5][:18],flush=True)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        h,*w=map(int,arg.split(','))
        test(h,tuple(w))
