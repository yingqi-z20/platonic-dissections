from probe import *
def one(h,w,t,mode):
    I,X,T,W=grid(h-1)
    mo=[]
    for u in range(max(t-1,0),t+4):
        a=mats(h-1,tuple(i-1 for i in w),u)
        x=np.ones((len(a),1))
        mo.append(np.column_stack((a,-x,x*0,x*(t-u),x*0)) if not mode else np.column_stack((a,x*0,-x,x*0,x*(t-u))))
    return np.vstack(mo)
def run(h,w):
    I,X,T,W=grid(h-1)
    u=h-w[0];v=h-sum(w[1:])
    a=one(h,w,u,0);b=one(h,w,v,1)
    obj=np.r_[-W,0,0,0,0]
    mat=np.vstack((a,b))
    more=np.zeros((2,len(W)+4));more[:,-4:-2]=[[10,1],[4,7]]
    res=linprog(obj,A_ub=np.vstack((mat,more)),b_ub=np.r_[np.zeros(len(mat)),11,11],bounds=[(0,None)]*len(W)+[(None,None)]*4,method='highs',options={'threads':1})
    print('shape',h,w,'min',-res.fun if res.success else res.status,'lambda',np.round(res.x[-4:],2) if res.success else '-',flush=True)
    if res.success:
        print([(T[i],round(x,4)) for i,x in enumerate(res.x[:-4]) if x>1e-5][:12],flush=True)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        h,*w=map(int,arg.split(','))
        run(h,tuple(w))
