"""Block by u=x-L e_i. A position at x has exactly two choices below a given u."""
from itertools import product,permutations,combinations
from collections import defaultdict
from pathlib import Path
def area(k):return [r for r in product(range(k+1),repeat=3) if sum(r)<=k]
def step(u,j,s=1):return tuple(x+s*(i==j) for i,x in enumerate(u,1))
def columns(k,t=1,side=0,mode=0):
    ids={}
    def new(key):
        if key not in ids:ids[key]=len(ids)+1
        return ids[key]
    cls=[]
    def excl(row):
        for a,b in combinations(row,2):cls.append([-a,-b])
    def exact(row):cls.append(list(row));excl(row)
    U=area(k)
    B=defaultdict(list);A=defaultdict(list)
    for u in area(k+1):
        for i,j,p,l in permutations(range(4)):
            v=step(u,p)
            if sum(u)==k+1 and p!=0:continue
            g=new(('g',u,i,j,p,l))
            o=sum(x>y for x,y in combinations((i,j,p,l),2))%2
            B[v,l,o].append(g)
            A[u,i,j].append(g)
    for v in area(k+1):
        f=new(('B',v))
        for l in range(4):
            for o in range(2):exact([-f]+B[v,l,o])
    trigger=[]
    for u in U:
        for i in range(4):
            h=new(('S',u,i));r=new(('mixed',u,i))
            if not i and (t==0 or min(u)<t):cls.append([h])
            if not i or sum(u)>side>=0:cls.append([-r]) if not i else cls.append([r])
            elif mode==0:cls.append([-r])
            else:trigger.append(r)
            for j in range(4):
                if j==i:continue
                row=A[u,i,j];excl(row)
                for v in row:cls.append([r,h,-v])
                cls.append([r,-h]+row)
    return ids,cls,trigger
if __name__=='__main__':
    from pysat.solvers import Solver
    for k in range(1,6):
        for t in [1,2,0]:
            for s in range(-1,k):
                i,c,act=columns(k,t,s)
                with Solver(name='g4',bootstrap_with=c) as q:
                    q.conf_budget(6000);r=q.solve_limited()
                    print(k,t,s,len(i),r,q.accum_stats()['conflicts'],flush=True)
                    if r is True and s<0:break
