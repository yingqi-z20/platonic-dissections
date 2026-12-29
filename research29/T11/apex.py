"""Open tetrahedral vertex. All B receiving sites are covered, all A up to radius m."""
from itertools import combinations
import time,sys
from corner import moves,plus
from pysat.solvers import Solver

def search(m,filename,limit,solver):
    st=time.time()
    mv=list(moves(2,3))
    U={(i,j,k) for i in range(m+1) for j in range(m-i+1) for k in range(m-i-j+1)}
    V={x for x in U if min(x)>=2}
    V.update(y for x in U for d,a,b in mv if min(y:=plus(x,d,1))>=2)
    active={x:i+1 for i,x in enumerate(sorted(V))}
    top=len(active)
    slots={};edge=[]
    def rules():
        nonlocal top
        for y,i in active.items():
            targets=[[-i] for b in range(8)]
            for g,(d,a,b) in enumerate(mv):
                x=plus(y,d,-1)
                if min(x)<0: continue
                top+=1;edge.append((x,g))
                slots.setdefault((x,a),[]).append(top)
                targets[b].append(top)
                if x in active:yield [-top,-active[x]]
            for row in targets:
                yield row
                for a,b in combinations(row,2): yield [-a,-b]
        for r in slots.values():
            for a,b in combinations(r,2): yield [-a,-b]
        for x in sorted(U):
            for a in range(3):yield slots.get((x,a),[])+([active[x]] if x in active else [])
    with Solver(name=solver,bootstrap_with=rules()) as sl:
        print('m',m,'U',len(U),'V',len(V),'vars',top,'clauses',sl.nof_clauses(),flush=True)
        sl.conf_budget(limit)
        res=sl.solve_limited()
        print(res,sl.accum_stats()['conflicts'],time.time()-st,flush=True)
        if not res:return
        model=sl.get_model();assert len(model)==top
        with open(filename,'w') as f:
            print(m,file=f)
            for (x,g),lit in zip(edge,model[len(active):],strict=True):
                if lit>0:print(*x,g,file=f)
if __name__=='__main__':search(int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),sys.argv[4] if len(sys.argv)>4 else 'cd19')
