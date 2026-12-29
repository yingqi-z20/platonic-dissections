"""Extend a solved open vertex with an annulus of adjustable edges."""
from corner import moves,plus
from itertools import combinations
from pysat.solvers import Solver
import time,sys,os
from rad import read

def shell(lo,hi):
    for i in range(hi+1):
        for j in range(hi-i+1):
            for k in range(max(0,lo+1-i-j),hi+1-i-j):
                yield i,j,k

def grow(m,file,src,inner,budget,backend,warm=None,preset=None):
    start=time.monotonic()
    mv=list(moves(2,3))
    A={};B={};keep=[];existing=set();typeB=set()
    with open(src) as f:
        before=int(f.readline())
        assert before>=inner
        for l in f:
            i,j,k,g=map(int,l.split());x=(i,j,k)
            d,a,b=mv[g];y=plus(x,d,1);existing.add((x,g));typeB.add(y)
            if min(sum(x),sum(y))<=inner:
                A[x]=A.get(x,0)|(1<<a)
                B[y]=B.get(y,0)|(1<<b)
                keep.append((x,g))
    if preset is not None:
        old=set(keep)
        for x,g in sorted(preset):
            if (x,g) in old:continue
            d,a,b=mv[g];y=plus(x,d,1)
            if x in B or y in A or (A.get(x,0)>>a&1) or (B.get(y,0)>>b&1):
                print('incompatible pin',x,y,g,flush=True);return False
            A[x]=A.get(x,0)|(1<<a)
            B[y]=B.get(y,0)|(1<<b)
            if sum(y)<=m+7:keep.append((x,g))
    fixed={}
    if warm is not None:
        radius,filename=warm
        for x,row in read(radius,filename):
            if before<sum(x)<=m+10:fixed[x]=row
    U=list(shell(inner,m))
    V={y:i+1 for i,y in enumerate(y for y in shell(inner,m+7) if min(y)>=2)}
    rows={};edge=[];phases=[];top=len(V)
    def rules():
        nonlocal top
        for y,i in V.items():
            if y in B:yield [i]
            if y in A:
                yield [-i]
                continue
            if sum(y)<=before or not fixed:phases.append(i if y in typeB else -i)
            elif y in fixed:phases.append(i if fixed[y]=='.' else -i)
            incoming=[[-i] for j in range(8)]
            for g,(d,a,b) in enumerate(mv):
                if B.get(y,0)>>b&1:continue
                x=(y[0]-d[0],y[1]-d[1],y[2]-d[2])
                if min(x)<0 or sum(x)<=inner or A.get(x,0)>>a&1 or x in B:continue
                top+=1;edge.append((x,g));incoming[b].append(top)
                rows.setdefault((x,a),[]).append(top)
                if x in V and sum(x)>m:yield [-top,-V[x]]
                if (x,g) in existing or (x in fixed and fixed[x]!='.' and fixed[x][a]==chr(65+g)):phases.append(top)
            for b,row in enumerate(incoming):
                if B.get(y,0)>>b&1:continue
                yield row
                for u,v in combinations(row,2):yield [-u,-v]
        for x in U:
            for a in range(3):
                if A.get(x,0)>>a&1:continue
                row=rows.setdefault((x,a),[])
                if x in V:row.append(V[x])
                yield row
        for row in rows.values():
            for u,v in combinations(row,2):yield [-u,-v]
    with Solver(name=backend,bootstrap_with=rules()) as s:
        print('radius',m,'before',before,'fixed through',inner,'shell',len(U),'binary',top,'clauses',s.nof_clauses(),'sec',round(time.monotonic()-start,2),flush=True)
        s.set_phases(phases);s.conf_budget(budget)
        result=s.solve_limited()
        print('solution',result,'conflicts',s.accum_stats()['conflicts'],'total',round(time.monotonic()-start,2),flush=True)
        if not result:return False
        model=s.get_model()
        assert len(model)==top
        with open(file+'.part','w') as f:
            print(m,file=f)
            for x,g in keep:print(*x,g,file=f)
            for (x,g),v in zip(edge,model[len(V):]):
                if v>0:print(*x,g,file=f)
        os.replace(file+'.part',file)
        return True
if __name__=='__main__':
    m,file,src,k,limit,name=sys.argv[1:7]
    warm=(int(sys.argv[7]),sys.argv[8]) if len(sys.argv)>7 else None
    grow(int(m),file,src,int(k),int(limit),name,warm)
