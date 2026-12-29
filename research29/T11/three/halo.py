"""Use a conditional exact-cover constraint at all sites reached from the inner test set."""
from custom import *
from functools import lru_cache

class Halo:
    def __init__(self,data,cap=3):
        self.rays,self.H=data
        self.lab=labels(self.H)
        self.k=len(self.rays)
        self.h=self.enc([sum(t[0]) for t in self.rays])
        assert self.k<=4 and all(sum(t[0])<=8 for t in self.rays)
        self.cap=cap
        self.bound=cap*self.h+(1 if min(self.rays[0][2]) and cap==3 else 0)
        W=tuple(tuple(self.enc([r[i][j] for r in self.rays]) for j in range(4)) for i in range(3))
        self.D=[tuple(tuple(w[i] for i in g[1:]) for w in W) for g in G]
        self.rules=sorted(set((t,tuple(D)) for D in self.D for t in D))
        self.zero=(0,0,0)
    def enc(self,v):return sum(int(t)<<(6*i) for i,t in enumerate(v))
    def decode(self,x):
        a=[]
        for _ in range(self.k):
            d=(x+32)%64-32
            x=(x-d)//64;a.append(d)
        assert x==0
        return tuple(a)
    @lru_cache(5000)
    def signs(self,x):
        a=self.decode(x)
        return min(a)>=0,max(a)>0 or x==0
    def strong(self,x):return all(self.signs(t)[0] for t in x)
    def possible(self,x):return all(self.signs(t)[1] for t in x)
    def sure(self,x):return self.strong(x) and self.signs(self.bound-sum(x))[0]
    def cross(self,x,use,accept):
        for a,D in self.rules:
            y=tuple(u-v for u,v in zip(x,a))
            if not use(y):continue
            for d in D:
                z=add(y,d)
                if accept(z):yield z
    def bfs(self,m,kind=0):
        keep={self.zero};front=keep
        for step in range(m):
            use=self.strong if kind in (0,1) else self.possible
            ok=self.sure if kind==0 else self.strong if kind==2 else self.possible
            q={z for x in front for z in self.cross(x,use,ok)}
            front=q-keep;keep=keep|front
        return tuple(sorted(keep))
    def candidate(self,y,g):return self.possible(y)
    def prepare(self,rows):
        self.rows=sorted(set(rows));m=len(self.rows)
        index={x:j for j,x in enumerate(self.rows)}
        moves={}
        for x in self.rows:
            for g,T in enumerate(self.D):
                for d in T:
                    y=tuple(u-v for u,v in zip(x,d))
                    if self.candidate(y,g) and (y,g) not in moves:
                        moves[y,g]=tuple(index.setdefault(add(y,f),len(index)) for f in T)
        self.n=len(moves)+m
        self.index=index
        self.first=len(moves)+1
        self.links=[[] for i in range(24*len(index))]
        self.effects=[set() for i in range(m)]
        for i,((y,g),d) in enumerate(moves.items(),1):
            for x,B in zip(d,self.lab[g]):
                for b in B:self.links[24*x+b].append(i)
                if x<m:self.effects[x].add(i)
    def clauses(self,assume=False):
        for i,x in enumerate(self.rows):
            q=self.first+i
            a=[] if not assume else [-self.n-1-i]
            if self.sure(x):yield a+[q]
            else:
                for z in sorted(self.effects[i]):yield a+[-z,q]
            for j in range(24):yield a+[-q]+self.links[24*i+j]
        for row in self.links:
            for a,b in combinations(row,2):yield [-a,-b]
    def get(self,test,extract=False,budget=50000):
        from pysat.solvers import Solver
        self.prepare(test)
        with Solver(name='g4',bootstrap_with=self.clauses(extract),with_proof=not extract) as s:
            s.conf_budget(budget)
            if extract:
                a=list(range(self.n+1,self.n+1+len(self.rows)))
                if s.solve_limited(assumptions=a) is not False:return None
                core=s.get_core()
                return tuple(sorted(self.rows[i-1-self.n] for i in core))
            if s.solve_limited() is not False:return None
            proof=[p.strip() for p in s.get_proof() if not p.startswith('d')]
            if not proof or proof[-1]!='0':proof.append('0')
            return proof

if __name__=='__main__':
    f=open('tmp/o443').readlines()
    for i in map(int,sys.argv[1:]):
        h=Halo(parse(f[i]))
        for kind,m in [(0,5),(0,8),(0,14),(1,5),(2,4),(1,7),(2,5),(3,3),(3,4)]:
            t=time.time();u=h.bfs(m,kind)
            print('probe',i,kind,m,len(u),end=' ',flush=True)
            if len(u)>9000:print('skip',flush=True);continue
            core=h.get(u,True)
            print(len(core or []),round(time.time()-t,2),flush=True)
            if core:
                Path(f'tmp/h{i}.tpl').write_text(repr(core))
                break
