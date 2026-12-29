"""Produce finite instances. The search program only needs A-to-B adjacencies."""
from pathlib import Path
from itertools import combinations,permutations
import sys, contextlib, io
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent.parent/'unbounded'))
import check_t11_wall as w
D=w.DARTS
with contextlib.redirect_stdout(io.StringIO()):
    walls = [w.check_wall(i) for i in range(4)]

def status(x,c,axes):
    k=min(axes,key=lambda i:x[i])
    return int(w.is_b(k,x[k],c))

def edge(i,j,pad=7):
    a,b=w.WIDTH[i]+pad,w.WIDTH[j]+pad
    sites=[(x,y,c) for x in range(a) for y in range(b) for c in range(11)]
    ids={s:n for n,s in enumerate(sites)}
    for x,y,c in sites:
        mask=0
        adj=[]
        for g,(d,dc,L,R) in enumerate(D):
            u,v,t=x+d[i],y+d[j],(c+dc)%11
            dst=ids.get((u,v,t),-1)
            if min(u,v)>=0 and dst==-1:
                if (w.selected(walls,j,y,c,g) if u>=a else w.selected(walls,i,x,c,g)):
                    mask |= 1<<L
            adj.append(dst)
            u,v,t=x-d[i],y-d[j],(c-dc)%11
            if min(u,v)>=0 and (u>=a or v>=b):
                if (w.selected(walls,j,v,t,g) if u>=a else w.selected(walls,i,u,t,g)):
                    mask |= 1<<(3+R)
        fixed=(mask>=8) if mask else (-1 if min(x,y)>=2 else 0)
        init=status({i:x,j:y},c,[i,j])
        yield (x,y,c,-1), int(fixed),init,mask,adj

def tetra_pts(N):
    for x in range(N+1):
        for y in range(N+1-x):
            for z in range(N+1-x-y):
                yield x,y,z,N-x-y-z

def tetra(N,phase=0):
    sites=list(tetra_pts(N))
    ids={s:n for n,s in enumerate(sites)}
    for x in sites:
        c=(phase+sum(i*t for i,t in enumerate(x)))%11
        adj=[]
        for g,(d,dc,L,R) in enumerate(D):
            y=(x[0]+d[0],x[1]+d[1],x[2]+d[2],x[3]+d[3])
            adj.append(ids.get(y,-1) if min(y)>=2 else -1)
        fixed=0 if min(x)<2 else (1 if max(x)<9 else -1)
        init=status(x,c,range(4))
        yield x,fixed,init,0,adj

def write(gen):
    print(*(k for _,_,L,R in D for k in (L,3+R)))
    for x,f,i,m,a in gen:
        print(*x,f,i,m,*a)

if __name__=='__main__':
    if sys.argv[1][0]=='e':write(edge(*map(int,sys.argv[1][1:]),*map(int,sys.argv[2:])))
    else:write(tetra(*map(int,sys.argv[1:])))
