from collections import Counter
from boards import w,D
import sys
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components,maximum_bipartite_matching,breadth_first_order

def types(fn):
    data=''.join(open(fn).read().split())
    i=0;types=[]
    while i<len(data):
        types.append(data[i]=='.')
        i+=1 if types[-1] else 3
    return np.array(types)
def analyze(board,fn):
    t=types(fn)
    data=np.loadtxt(board,skiprows=1,dtype=int)
    print(board,fn,len(data),len(t), sum(t),np.count_nonzero(t!=np.where(data[:,4]>=0,data[:,4],data[:,5])))
    m=len(data)
    sel=np.arange(m*11).reshape(m,11)
    active=(np.arange(11)[None,:]>=3)==t[:,None]
    active &= ((data[:,6,None]>>np.arange(11))&1)==0
    al=sel[active&~t[:,None]];br=sel[active&t[:,None]]
    id0=np.zeros(m*11,int)-1;id0[al]=np.arange(len(al));id0[br]=np.arange(len(br))
    I,J=[],[]
    for g,(d,dc,a,b) in enumerate(D):
        ids=np.where((data[:,7+g]>=0)&~t&t[data[:,7+g]])[0]
        L=id0[11*ids+a];R=id0[11*data[ids,7+g]+3+b]
        which=(L>=0)&(R>=0)
        I.extend(L[which]);J.extend(R[which])
    A=csr_matrix((np.ones(len(I)),(I,J)),shape=(len(al),len(br)))
    print(A.shape,'deg',np.bincount(np.diff(A.indptr)),np.bincount(np.diff(A.tocsc().indptr)))
    for z,(M,O) in enumerate(((A,al),(A.T.tocsr(),br))):
        Y=maximum_bipartite_matching(M,perm_type='row')
        hl=np.where(maximum_bipartite_matching(M,perm_type='column')==-1)[0]
        ix=np.where(Y>=0)[0]
        X=csr_matrix((np.ones(len(ix)),(ix,Y[ix])),shape=M.T.shape)
        Q=M@X
        K,lab=connected_components(Q,connection='strong')
        visits=[breadth_first_order(Q,p,directed=True,return_predecessors=False) for p in hl]
        print('side',z,'holes',len(hl),'scc',Counter(lab).most_common(6),'reach',Counter(map(len,visits)).most_common(12),'max',max(map(len,visits),default=0),'all',len(set(i for v in visits for i in v)))
        print('holes examples', [(data[o//11,:4].tolist(),int(o%11),len(v)) for o,v in zip(O[hl[:10]],visits)])
if __name__=='__main__':analyze(*sys.argv[1:3])
