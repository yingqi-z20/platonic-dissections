"""Apex type implications induced by the forced rows (diagnostic)."""
from itertools import combinations
from pysat.solvers import Solver
from adapt import mesh,simplex,read
from force import plus
from collections import Counter,defaultdict
import sys
def dependencies(v,cut):
    U={x for x in simplex(max(cut,18)) if sum(x)<=cut or (min(x)<2 and max(x)<=8)}
    steps=list(mesh(v));V={x for x in U if min(x)>=2}
    V.update(y for x in U for d,a,b in steps if min(y:=plus(x,d))>=2)
    T=set(V)
    for y in V:
        for d,a,b in steps:
            x=plus(y,d,-1)
            if min(x)>=2:T.add(x)
    T=sorted(T)
    ids={x:i+1 for i,x in enumerate(T)}
    n=len(T)
    with Solver(name='g4') as s:
        out={}
        def amo(row):
            for a,b in combinations(row,2):s.add_clause([-a,-b])
        for y in sorted(V):
            recv=[[-ids[y]] for i in range(8)]
            for g,(d,a,b) in enumerate(steps):
                x=plus(y,d,-1)
                if min(x)<0:continue
                n+=1
                recv[b-3].append(n);out.setdefault((x,a),[]).append(n)
                if x in ids:s.add_clause([-n,-ids[x]])
            for w in recv:s.add_clause(w);amo(w)
        for w in out.values():amo(w)
        for x in U:
            for a in range(3):s.add_clause(out.get((x,a),[])+([ids[x]] if x in ids else []))
        print('core',len(U),'variables',len(V),len(ids),'clauses',s.nof_clauses())
        adj={};bad=set()
        for x in ids:
            for i in (ids[x],-ids[x]):
                res,imp=s.propagate(assumptions=[i])
                if not res:
                    bad.add(i);adj[i]=set()
                else:adj[i]={z for z in imp if abs(z)<=len(T) and z!=i}
        return adj,bad,T
def inspect(v,cut,r,src,file):
    adj,bad,T=dependencies(v,cut)
    s={x:(l=='.') for x,l in read(r,src) if sum(x)<cut+40}
    lits={i if s[x] else -i for i,x in enumerate(T,1)}
    miss={i:{j for j in adj[i] if -j in lits} for i in lits if {-j for j in adj[i]}&lits}
    print('forced',len(bad),'violated',len(bad&lits),'implications',sum(map(len,adj.values())),'violated sources',len(miss),'violations',sum(map(len,miss.values())))
    print('implication counts',Counter(map(len,adj.values())).most_common(20),'max',max(map(len,adj.values())))
    print('cycles',[(T[abs(i)-1],i,len(adj[i]),len([j for j in adj[i] if i in adj[j]])) for i in adj if len([j for j in adj[i] if i in adj[j]])>2][:8])
    print('bad',[(T[abs(i)-1],i>0,len(miss.get(i,()))) for i in bad&lits][:10])
    print('miss',[(T[abs(i)-1],i>0,len(miss.get(i,()))) for i in miss][:12])
    with open(file,'w') as f:
        print(len(T),len(bad),sum(map(len,adj.values())),file=f)
        for x in T:print(*x,file=f)
        for i in bad:print(i,file=f)
        for i in adj:
            for j in adj[i]:print(i,j,file=f)
if __name__=='__main__':inspect(*map(int,sys.argv[1:4]),*sys.argv[4:])
