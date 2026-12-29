"""Solve a prefix of the vertex with free exterior and a preference for current types."""
import sys,time,math,os
from itertools import combinations
from pysat.solvers import Solver
from rad import read

def simplex(r):
    for i in range(r+1):
        for j in range(r-i+1):
            for k in range(r-i-j+1):
                yield (i,j,k)

def mesh(v):
    with open('tmp/seed') as f:
        for _ in range(24):
            *d,a,b=map(int,next(f).split())
            d.pop(v)
            yield tuple(d),a,b

def solve(v,r,original,m,level,limit,solver,output):
    t=time.monotonic()
    state={x:l for x,l in read(r,original) if sum(x)<=m+10}
    steps=list(mesh(v))
    U=list(simplex(m)); V=[x for x in simplex(m+7) if min(x)>=2]
    ids={x:i+1 for i,x in enumerate(V)}
    n=len(V)
    phases=[i if state[x]=='.' else -i for x,i in ids.items()]
    with Solver(name=solver) as s:
        A={};edges=[]
        def amo(row):
            for a,b in combinations(row,2):s.add_clause([-a,-b])
        for y,j in ids.items():
            if sum(y)>level:s.add_clause([phases[j-1]])
            incoming=[[-j] for _ in range(8)]
            for g,(d,a,b) in enumerate(steps):
                x=(y[0]-d[0],y[1]-d[1],y[2]-d[2])
                if min(x)<0:continue
                if sum(x)>level and state[x]=='.':continue
                if sum(y)>level and state[y]!='.':continue
                n+=1;edges.append((x,g))
                A.setdefault((x,a),[]).append(n);incoming[b-3].append(n)
                if x in ids:s.add_clause([-n,-ids[x]])
                if state[x]!='.' and state[x][a]==chr(65+g):phases.append(n)
            for row in incoming:s.add_clause(row);amo(row)
        for row in A.values():amo(row)
        for x in U:
            for a in range(3):s.add_clause(A.get((x,a),[])+([ids[x]] if x in ids else []))
        print('core',m,'mobile',level,'vars',n,'clauses',s.nof_clauses(),'setup',round(time.monotonic()-t,2),flush=True)
        s.set_phases(phases)
        if os.getenv("CORES"):
            # Release types implicated in a conflict, while keeping other sites fixed.
            pref=[i if state[x]=='.' else -i for x,i in ids.items() if sum(x)<=level]
            fixed=set(pref)
            rng=__import__("random").Random(731)
            pref.sort(key=lambda v:-sum(V[abs(v)-1]))
            for step in range(2000):
                s.conf_budget(limit)
                res=s.solve_limited(assumptions=[i for i in pref if i in fixed])
                if res is not False:break
                conflict=s.get_core()
                if not conflict:break
                keys=sorted(conflict,key=lambda x:(sum(V[abs(x)-1])//8, rng.random()))
                for i in keys[:int(os.getenv("CORES"))]:fixed.discard(i)
                if step%100==99:print('saturate',step+1,len(pref)-len(fixed),s.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
                if time.monotonic()-t>float(os.getenv("LIMIT","50")):
                    res=None
                    break
            print('rounds',step+1,'mobile',len(pref)-len(fixed),flush=True)
        else:
            s.conf_budget(limit);res=s.solve_limited()
        print('sat',res,'conflicts',s.accum_stats()['conflicts'],'seconds',round(time.monotonic()-t,2),flush=True)
        if not res:return
        model=s.get_model()
        ty={x for x,i in ids.items() if model[i-1]>0}
        changed={x for x in V if (x in ty)!=(state[x]=='.')}
        print('flips',len(changed),'net',2*len(changed&ty)-len(changed),'by distance',[(a,len([x for x in changed if sum(x)//5==a])) for a in range((m+7)//5+1)],flush=True)
        if output:
            with open(output,'w') as f:
                print(m,file=f)
                for (x,g),lit in zip(edges,model[len(V):],strict=True):
                    if lit>0:print(*x,g,file=f)
if __name__=='__main__':
    v,r,src,m,level,limit,solver,p=sys.argv[1:]
    solve(int(v),int(r),src,int(m),int(level),int(limit),solver,p)
