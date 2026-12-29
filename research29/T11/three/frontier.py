"""Select a small contradictory set of incidence equations, exploring from a single forced site."""
from oneproof import *
from pysat.solvers import Solver

class Front:
    def __init__(self,D):
        self.D=D;self.W,H,self.bound=D
        self.zero=(0,)*len(self.bound);self.origin=(self.zero,)*3
        self.lab=labels(H);self.offset=[tuple(tuple(w[i] for i in g[1:]) for w in self.W) for g in G]
        self.parents={};self.by={};self.pos={};self.rows=[];self.n=0
        self.act={};self.new=set();self.intent=[];self.touch={};self.tokens=[]
    def var(self):self.n+=1;return self.n
    def inside(self,x):
        return sure(x) and all(sum(a)<=b for a,b in zip(zip(*x),self.bound))
    def site(self,x):
        if x not in self.by:
            self.by[x]=[[] for i in range(24)]
            self.touch[x]=set()
            self.act[x]=self.var()
        return self.act[x]
    def select(self,x,solver):
        if x in self.pos:return
        self.pos[x]=len(self.rows);self.rows.append(x)
        q=self.site(x)
        a=self.var();self.tokens.append(a)
        if self.inside(x):solver.add_clause([-a,q])
        for g,D in enumerate(self.offset):
            for f in D:
                z=parent(x,f)
                if not possible(z) or (z,g) in self.parents:continue
                t=self.var();self.parents[z,g]=t
                for j,d in enumerate(D):
                    e=shift(z,d);b=self.site(e)
                    solver.add_clause([-t,b])
                    self.touch[e].add(t)
                    for u in self.lab[g][j]:
                        r=self.by[e][u]
                        for v in r:solver.add_clause([-v,-t])
                        r.append(t)
        for r in self.by[x]:solver.add_clause([-a,-q]+r)
    def solve(self,limit=2000,budget=8000,policy=0,trace=False):
        tick=time.time()
        with Solver(name='g4') as s:
            for t in range(30):
                if t==0:nxt=[self.origin]
                self.select_all(nxt,s)
                s.conf_budget(budget)
                ok=s.solve_limited(assumptions=self.tokens)
                if trace:
                    print('step',t,len(self.pos),len(self.by),self.n,ok,round(time.time()-tick,2),flush=True)
                if ok is None:return None
                if not ok:
                    r=s.get_core();assert r
                    return tuple(x for x,v in zip(self.rows,self.tokens) if v in r)
                model=s.get_model()
                nxt=[]
                for x,k in self.act.items():
                    if x in self.pos:continue
                    seen=model[k-1]>0 and any(model[a-1]>0 for a in self.touch[x])
                    if seen or (policy in (1,3) and self.inside(x)) or (policy in (2,3) and sure(x)):nxt.append(x)
                if not nxt or len(self.pos)+len(nxt)>limit:return None
            return None
    def select_all(self,nxt,s):
        for x in sorted(nxt):self.select(x,s)
def probe(file,ids,mode,cap,limit):
    rows=Path(file).read_text().splitlines()
    for i in ids:
        d=data(rows[i]);s=Front(d);tick=time.time()
        core=s.solve(limit,cap,mode)
        print(i,len(s.rows),len(s.by),len(core or []),round(time.time()-tick,2),flush=True)
        if core:Path(f'tmp/front{i}.tpl').write_text(repr(core))
if __name__=='__main__':
    probe(sys.argv[1],list(map(int,sys.argv[5:])),*map(int,sys.argv[2:5]))
