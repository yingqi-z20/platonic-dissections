"""Check the pointwise integer potentials and calculate their translation loss."""
from itertools import permutations,combinations
from collections import defaultdict,Counter
import sys
G=list(permutations(range(4)))
def parity(p):return sum(a>b for a,b in combinations(p,2))%2
def slotA(g):return g.index(g[0]^2)-1
def slotB(g):return 3+2*g.index(1)+parity(g)
def remap(p,t):
    if t<3:
        a=p[0];b=p[t+1]
        return (a or b)-1 if not(a and b) else 6-a-b-1
    return 3+2*p[(t-3)//2]+((t-3)%2^parity(p))
def get(path,N):
    weight=defaultdict(lambda:[0]*11)
    for line in open(path):
        *x,t,w=map(int,line.split())
        assert len(x)==4 and sum(x)==N and min(x)>=0 and 0<=t<=11
        if t==11:continue
        for g in G:
            y=tuple(x[g.index(i)] for i in range(4))
            weight[y][remap(g,t)]+=w
    return weight
def image(x,g,s,z,sign=1):
    v=(-2*s-z,s,s,z)
    return tuple(t+sign*v[i] for t,i in zip(x,g))
def check(w,s,z):
    zero=[0]*11
    base=0;neg=0;edges=0
    D=Counter()
    for x,W in w.items():
        a=sum(W[:3]);b=sum(W[3:])
        base+=max(a,b) if min(x)>=s else a
        neg+=max(-sum(min(0,z) for z in W[:3]),-sum(min(0,z) for z in W[3:]) if min(x)>=s else 0)
        for g in G:
            for side,p in [(1,slotA(g)),(-1,slotB(g))]:
                if W[p]>=0 or (side<0 and min(x)<s):continue
                y=image(x,g,s,z,side)
                if min(y)<(s if side>0 else 0):continue
                q=slotB(g) if side>0 else slotA(g)
                assert W[p]+w.get(y,zero)[q]>=0,(x,p,W[p],y,q,w.get(y,zero)[q])
                edges+=1
                # shifting by eps*(e_j-e_i) goes outside only at the exposed coordinate
                i,j=g.index(0),g.index(3)
                if side<0:i,j=j,i
                for h,k in enumerate([i,j]):
                    D[h,x,k,p]=max(D[h,x,k,p],-W[p])
    losses=[]
    for h in range(2):
        loss=0
        for x,W in w.items():
            for k in range(4):
                loss+=max(sum(D[h,x,k,p] for p in I) for I in (range(3),range(3,11)))
        losses.append(loss)
    print('sites',len(w),'arcs',edges,'total',base,'negative',neg,'facet losses',losses)
    return base,neg,losses
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    w=get(sys.argv[1],int(sys.argv[2]))
    check(w,2,3)
