"""Search separating weights on target points using only permuted containing boxes."""
from corners import *
from time import time
import numpy as np
import warnings
from scipy.optimize import linprog
warnings.filterwarnings('ignore',message='Unrecognized options')

def comp(n):
    for a in range(n+1):
        for b in range(n-a+1):
            for c in range(n-a-b+1):
                yield a,b,c,n-a-b-c
@lru_cache(None)
def allx(h,r):
    X=[];I=[];tags=[];sizes=[]
    for n,m,x in layer(h,r):
        for a,b in pts(n):
            t=sorted(set(permutations(a)))
            I.extend([len(tags)]*len(t))
            X.extend(t);tags.append(a);sizes.append(b)
    return np.array(X),np.array(I),tags,np.array(sizes)
def shifts(w,u):
    return np.array([x for x in comp(u) if all(x[i]>=x[i+1] or w[i]!=w[i+1] for i in range(3))])
def capacity(h,r,w,u):
    X,I,tags,sizes=allx(h,r)
    shape=np.array(w)
    trs=shifts(w,u)
    out=[]
    for a in trs:
        ok=np.all((X>=a)&(X<a+shape),axis=1)
        out.append(np.bincount(I[ok],minlength=len(tags)))
    return np.array(out)
def dual(h,r,u,v,w):
    X,I,tags,size=allx(h,r)
    T=np.array([capacity(h,r,w,j) for j in ()])
    a=capacity(h,r,w,u)
    b=capacity(h,r,w,v)
    p=(11+r)//2
    mat=np.vstack((np.column_stack((a,-np.ones(len(a)),np.zeros(len(a)))),np.column_stack((b,np.zeros(len(b)),-np.ones(len(b))))))
    obj=np.r_[-size,p,11-p]
    res=linprog(np.ones(len(obj)),A_ub=np.vstack((mat,obj)),b_ub=np.r_[np.zeros(len(mat)),-1],method='highs',options={'threads':1})
    if not res.success:return None
    for scale in [1,5,10,60,120,1000,100000,100000000]:
        z=np.rint(scale*res.x[:-2]).astype(np.int64)
        if np.max(a@z)*p+np.max(b@z)*(11-p)<size@z:
            return [(*tags[i],int(v)) for i,v in enumerate(z) if v]
    raise ValueError('could not extract weights')
def run(h,r):
    t=time();left=[];wins=0
    with open(f'tmp/sep{h}-{r}','w') as f:
        for u,v,w in boxes(h,r):
            if not quick(h,r,u,v,w):continue
            Z=dual(h,r,u,v,w)
            if Z is None:left.append((u,v,w))
            else:
                print(u,v,*w,len(Z),*[i for j in Z for i in j],file=f)
                wins+=1
    with open(f'tmp/sepleft{h}-{r}','w') as f:
        for u,v,w in left:print(u,v,*w,file=f)
    print(h,r,'excluded',wins,'left',len(left),round(time()-t,2),flush=True)
if __name__=='__main__':
    for h in map(int,sys.argv[1:]):run(h,3)
