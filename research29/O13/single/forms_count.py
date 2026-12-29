from generate import *
from sample import *
def uncertain(R):
    X,Y=(tuple(zip(*(wall(r[j:j+3])for r in R)))for j in (3,6))
    obj=set()
    for a,b in zip(X,Y):
        d=lin(a,b,-1)
        if max(d)>0:d=scale(d,-1)
        assert max(d)<=0
        for z in X+Y:
            x=lin(d,z,-1)
            if min(x)<0<max(x):
                y=normray(x)
                obj.add(min(y,scale(y,-1)))
    return obj
if __name__=='__main__':
    f=Counter();t=Counter()
    for i,R,V in allj():
        k=len(uncertain(R));f[k]+=1;t[k]+=len(V)
    print(f,t)
