"""Create an interior seed in which forced sites near a corner are completely covered."""
from itertools import combinations
from pysat.solvers import Solver
import sys,time
from adapt import read,mesh,simplex
import random
def plus(x,d,sign=1):return tuple(a+sign*b for a,b in zip(x,d))
def solve(v,src,r0,d0,freeze,num,file):
    t=time.monotonic()
    state={x:l for x,l in read(r0,src) if sum(x)<max(d0,18)+25}
    U={x for x in simplex(max(d0,18)) if sum(x)<=d0 or (min(x)<2 and max(x)<=8)}
    steps=list(mesh(v))
    V={x for x in U if min(x)>=2}
    V.update(y for x in U for d,a,b in steps if min(y:=plus(x,d))>=2)
    T=set(V)
    for y in V:
        for d,a,b in steps:
            x=plus(y,d,-1)
            if min(x)>=0 and state[x]=='.':T.add(x)
    ids={x:i+1 for i,x in enumerate(sorted(T))}
    n=len(ids)
    prefs=[i if state[x]=='.' else -i for x,i in ids.items()]
    with Solver(name='g4') as s:
        edges=[];out={}
        def amo(row):
            for a,b in combinations(row,2):s.add_clause([-a,-b])
        for y in sorted(V):
            recv=[[-ids[y]] for i in range(8)]
            for g,(d,a,b) in enumerate(steps):
                x=plus(y,d,-1)
                if min(x)<0:continue
                n+=1;edges.append((x,y,a,b,g))
                recv[b-3].append(n)
                out.setdefault((x,a),[]).append(n)
                if x in ids:s.add_clause([-n,-ids[x]])
                if state[x]!='.' and state[x][a]==chr(65+g):prefs.append(n)
            for w in recv:s.add_clause(w);amo(w)
        for w in out.values():amo(w)
        for x in U:
            for a in range(3):
                s.add_clause(out.get((x,a),[])+([ids[x]] if x in ids else []))
        s.set_phases(prefs)
        # Relax conflicting labels one at a time.
        rng=random.Random(num)
        keys=prefs[:len(ids)];rng.shuffle(keys)
        pinned=set(keys)
        for j in range(5000):
            s.conf_budget(35000);res=s.solve_limited(assumptions=[i for i in keys if i in pinned])
            if res is not False:break
            c=s.get_core()
            if not c:break
            rng.shuffle(c)
            for i in sorted(c,key=lambda i:sum(list(ids)[abs(i)-1])//9)[:freeze]:pinned.remove(i)
        print(d0,'sites',len(U),len(V),len(T),'round',j,'sat',res,'conflicts',s.accum_stats()['conflicts'],'time',round(time.monotonic()-t,2),flush=True)
        if not res:return
        model=s.get_model(); assert len(model)==n
        changes={x:int(model[i-1]>0) for x,i in ids.items() if (model[i-1]>0)!=(state[x]=='.')}
        assert all(not b or x in V for x,b in changes.items())
        wanted=[edge for edge,lit in zip(edges,model[len(ids):]) if lit>0]
        print('flips',len(changes),'net',2*sum(changes.values())-len(changes),'arcs',len(wanted),flush=True)
        with open(file,'w') as f:
            print(len(changes),len(wanted),file=f)
            for x,b in changes.items():print(*x,b,file=f)
            for x,y,a,b,g in wanted:print(*x,g,file=f)
if __name__=='__main__':
    for m in map(int,sys.argv[7:]):solve(int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),m,int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]+str(m))
