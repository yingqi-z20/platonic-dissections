from alt import *
from fix import cycles,save
from edge import Wall,Edge
from itertools import product
def faces(w,tag='a34',folder='tmp/layers'):
    t=Alt();t.test()
    H=[Wall(t,i,Path(folder)/('%s_%d_%d.sol'%(tag,i,w)),w) for i in range(4)]
    return t,H
def boundary(t,H,w,v=False):
    D={}
    for i,j in combinations(range(4),2):
        e=Edge(t,H,i,j,w+10)
        assert e.g==1
        D[i,j]=e.deficit(0)%11
        if v:print('deficit',i,j,D[i,j],flush=True)
    return D
def lift(H,D):
    L=[]
    for i,h in enumerate(H):
        V={}
        for d,seq in cycles(h).items():
            s=tuple(x%11 for x in d)
            if s not in V or len(V[s])>len(seq):V[s]=seq
        print('classes',i,len(V),flush=True);L.append(V)
    out=[]
    for u in product(*L):
        if all((u[i][j]+u[j][i]-d)%11==0 for (i,j),d in D.items()):
            out.append((sum(len(L[i][s]) for i,s in enumerate(u)),u))
    print('compatible',len(out),sorted(out)[:2])
    if out:
        z=min(out)[1]
        return [save(h,L[i][z[i]],'tmp/layers/r34_%d_%d.sol'%(i,h.w)) for i,h in enumerate(H)]
def start(w):
    t,H=faces(w)
    for h in H:h.check()
    D=boundary(t,H,w,True)
    K=lift(H,D)
    if K:boundary(t,K,w,True)
if __name__=='__main__':start(int(sys.argv[1]))
