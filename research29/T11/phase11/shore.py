"""Heuristic local cover with exposed alternating paths as optional ports."""
from itertools import combinations
from collections import defaultdict,Counter
from pysat.solvers import Solver
import sys,time,os
def test(cut,start,dst,budget,solver='cd19'):
    begin=time.time()
    R={};active={};row=defaultdict(list);edge={};dists={}
    with open(cut) as f:
        for line in f:
            p,k,d,free,soft,partner,*adj=map(int,line.split())
            R[p]=(k,d,free,soft,partner,adj)
            if free and p//11 not in active:
                active[p//11]=len(active)+1
                dists[p//11]=d
    prefs=[]
    for p,(k,d,free,soft,partner,adj) in R.items():
        for b in adj:
            key=(min(p,b),max(p,b))
            if key in edge:continue
            t=len(active)+len(edge)+1
            if b==partner:t=-t
            edge[key]=t
            row[p].append(t);row[b].append(t)
    def clauses():
        for p,choices in row.items():
            for a,b in combinations(choices,2):yield [-a,-b]
        for p,(k,d,free,soft,partner,adj) in R.items():
            if soft:continue
            v=row[p]
            if free:
                off=active[p//11]*(1 if (p%11>=3)==bool(k) else -1)
                yield v+[off]
                for a in v:yield [-a,-off]
            elif partner<0 or partner//11 in active:yield v
            else:
                for a in row[partner]:yield v+[-a]
    with Solver(name=solver,bootstrap_with=clauses()) as s:
        print('region',len(active),'edges',len(edge),'clauses',s.nof_clauses(),flush=True)
        s.set_phases([-i for i in range(1,len(active)+len(edge)+1)])
        if os.getenv("PIN"):
            for v,b in active.items():
                if dists[v]>int(os.environ['PIN']):s.add_clause([-b])
        s.conf_budget(int(budget))
        res=s.solve_limited()
        print('SAT',res,s.accum_stats(),'time',round(time.time()-begin,3),flush=True)
        if not res:return
        m=s.get_model();flip={u for u,b in active.items() if m[b-1]>0}
        print('changes',len(flip),Counter(dists[u] for u in flip))
        text=''.join(open(start).read().split())
        with open(dst,'w') as f:
            u=i=0;change=0
            while i<len(text):
                z=1 if text[i]=='.' else 3
                if u not in flip:f.write(text[i:i+z])
                else:
                    f.write('???' if z==1 else '.')
                    change+=z-2
                u+=1;i+=z
            f.write('\n')
        print('delta B',change,flush=True)
if __name__=='__main__':test(*sys.argv[1:])
