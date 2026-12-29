"""The two nonvertex offsets are independent points of two open simplexes."""
from angleproof import *
from math import lcm
import random

def data(line,interface=None):
    a,b,c,j,v,*nums=map(int,line.split())
    orders=(nums[:4],nums[4:])
    assert len(nums)==8
    H=tuple(tuple(i for i in range(24) if m>>i&1) for m in (a,b,c))
    lev=lambda x:[tuple(int(i>=t) for i in x) for t in range(1,max(x)+1)]
    u,w=map(lev,orders)
    h=lcm(*(sum(q) for q in u+w))
    floor=min((k for k in range(4) if k!=v),key=lambda k:nums[4+k])
    rays=[]
    for s,t in product(u,w):
        r=[None,None,None]
        fix=(t[floor]-t[v])*(h//sum(t));assert fix>=0
        r[j]=tuple(int(i==v)*(h+fix) for i in range(4))
        r[1-j]=tuple(int(i==v)*fix+s[i]*(h//sum(s)) for i in range(4))
        r[2]=tuple(int(i==v)*fix+t[i]*(h//sum(t)) for i in range(4))
        rays.append(r)
    if interface:
        rays=[tuple(tuple(sum(n*b[k][d] for b,n in zip(rays,row)) for d in range(4)) for k in range(3)) for row in interface]
    bound=tuple(sum(r[0]) for r in rays)
    W=[[tuple(t[j][i] for t in rays) for i in range(4)] for j in range(3)]
    return W,H,bound

def forced_boxes(line):
    a,b,c,j,v,*nums=map(int,line.split())
    u,w=nums[:4],nums[4:]
    A,B=[a,b][j],[a,b][1-j]
    def elems(m):return [p for i,p in enumerate(G) if m>>i&1]
    assert len({p[v] for p in elems(A)})==4
    assert len({p[0] for p in elems(B)})==2
    assert len({p[v] for p in elems(c)})==1
    assert u[v]==1 and sorted(u)==[0,0,1,2]
    assert w[v]==0 and sorted(w)==[0,1,1,2]

def verify(file,cert):
    lines=Path(file).read_text().splitlines()
    nstep,maxlen=0,0
    loaded={}
    with open(cert) as source:
        for i,code,nums,proof in readpaths(source):
            assert i not in loaded and code=='any'
            W,H,bound=data(lines[i])
            test=unpack(nums,len(bound))
            maxlen=max(maxlen,len(test))
            n,cs,T=formula_at_points(W,H,bound,test)
            rup=RUP(cs(False),n)
            for row in proof:
                assert all(0<abs(x)<=n for x in row)
                assert rup.check(row),(i,row)
                if row:rup.add(row)
                nstep+=1
            assert not proof[-1];loaded[i]=1
    assert set(loaded)<=set(range(len(lines)))
    for i,l in enumerate(lines):
        if i not in loaded:forced_boxes(l)
    print('real one-vertex cases',len(lines),'box obstruction',len(lines)-len(loaded),'largest set',maxlen,'RUP steps',nstep,'verified')

def sub(x,y):return tuple(a-b for a,b in zip(x,y))
def plus(x,y):return tuple(a+b for a,b in zip(x,y))
def shift(x,d):return tuple(plus(a,b) for a,b in zip(x,d))
def parent(x,d):return tuple(sub(a,b) for a,b in zip(x,d))
def sure(x):return all(min(a)>=0 for a in x)
def possible(x):return all(max(a)>0 or min(a)==0 for a in x)
class Grid:
    def __init__(self,D):
        self.W,self.H,self.bound=D
        self.zero=(0,)*len(self.bound)
        self.arcs=set()
        for g in G:
            A=tuple(tuple(w[i] for i in g[1:]) for w in self.W)
            for a in A:self.arcs.add((a,A))
        self.base={q for q,D in self.arcs}
        self.base.add((self.zero,)*3)
    def inside(self,x):
        return sure(x) and all(sum(a)<=b for a,b in zip(zip(*x),self.bound))
    def sites(self,mode,lim=1500):
        if mode=='base':return self.base
        if isinstance(mode,int):
            S=self.base.copy()
            if mode&1:
                for x,y in product(self.base,repeat=2):
                    z=tuple(t if min(t)>=0 else self.zero for t in parent(x,y))
                    if self.inside(z):S.add(z)
            if mode&2:
                for x in list(S):
                    for d,D in self.arcs:
                        if not sure(y:=parent(x,d)):continue
                        for f in D:
                            z=shift(y,f)
                            if self.inside(z):S.add(z)
            if mode&4:
                levels=set(t for x in self.base for t in x if t!=self.bound)
                for x in product(levels,repeat=3):
                    if self.inside(x):S.add(x)
            return S
        S=self.base.copy();front=S;use,depth=mode
        for _ in range(depth):
            nxt=set()
            for x in sorted(front):
                for d,D in self.arcs:
                    y=parent(x,d)
                    if not (possible(y) if use&1 else sure(y)):continue
                    for f in D:
                        z=shift(y,f)
                        if use&2 and not sure(z):continue
                        nxt.add(z)
                if len(nxt)>lim:break
            if len(nxt|S)>lim:break
            front=nxt-S;S|=nxt
        return S

def prove(D,sites,shrink=0,limit=10000):
    from pysat.solvers import Solver
    for step in range(shrink+1):
        n,cs,T=formula_at_points(*D,sites)
        trim=step<shrink
        with Solver(name='g4',bootstrap_with=cs(trim),with_proof=not trim) as s:
            s.conf_budget(limit)
            a=[] if not trim else list(range(n+1,n+len(T)+1))
            if trim:random.Random(4+step).shuffle(a)
            if s.solve_limited(assumptions=a) is not False:return None
            if trim:
                core=s.get_core();assert core
                sites=tuple(T[i-1-n] for i in core)
                continue
            proof=[p.strip() for p in s.get_proof() if not p.startswith('d')]
            if not proof or proof[-1]!='0':proof.append('0')
            return T,proof

def generate(file,outfile):
    start=time.time();cache={};stats=Counter()
    with open(outfile,'w') as out,open(outfile+'.todo','w') as left:
        for i,line in enumerate(open(file)):
            D=data(line);root=Grid(D);bucket=cache.setdefault(D[2],[])
            def go():
                for x in bucket[:10]:
                    if z:=prove(D,x):return z,'cache'
                for mode in ['base',1,7,(0,2),(1,2),(0,4),(3,4)]:
                    S=root.sites(mode,2800)
                    if z:=prove(D,S,3):return z,str(mode)
                return None,'todo'
            z,name=go();stats[name]+=1
            if z:
                T,p=z
                if T in bucket:bucket.remove(T)
                bucket.insert(0,T)
                print('v',i,'any',formatpoints(T),file=out)
                for row in p:print(row,file=out)
                out.flush()
            else:print(i,line.strip(),file=left,flush=True)
            if i%10==0 or name!='cache':print(i,name,len(z[0]) if z else '-',stats,round(time.time()-start,2),flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions disabled')
    {'generate':generate,'verify':verify}[sys.argv[1]](*sys.argv[2:])
