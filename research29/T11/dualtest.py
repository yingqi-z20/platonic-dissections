from relaxation import *
import warnings
warnings.filterwarnings('ignore',message='Unrecognized options')
def farkas(n,s,z):
    _,rows,cols,M=setup(n,s,z)
    t=time.time()
    res=linprog(np.ones(len(rows)),A_ub=-M.T,b_ub=np.zeros(len(cols)),bounds=(-1,1),method='highs',options={'threads':1,'time_limit':25})
    print(n,s,z,M.shape,res.success,res.fun,'time',round(time.time()-t,3),flush=True)
    if res.success and res.fun<-.1:
        p=np.ceil(np.maximum(-1,np.minimum(res.x,1))*1e6+.01).astype(np.int64)
        assert min(M.T@p)>=0 and p.sum()<0
        q=np.rint(res.x*100).astype(int)
        print('negative exact',p.sum(),'round100',min(M.T@q),Counter(q).most_common(6),flush=True)
        np.save(f'tmp/fk{n}_{s}_{z}.npy',p)
if __name__=='__main__':
    for n in map(int,sys.argv[3:]):farkas(n,int(sys.argv[1]),int(sys.argv[2]))
