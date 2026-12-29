"""Populate a finite set of labels near vertex 0 with formal nonnegative increments."""
from check import *
from itertools import product,chain
from collections import Counter
from functools import lru_cache

def single(line):
    T=fromline(line)
    k=sum(T[0][0])
    j=next(i for i,(w,H) in enumerate(T) if max(w)<k)
    coords=[i for i,x in enumerate(T[j][0]) if x]
    rays=[]
    for a in coords:
        rays.append(tuple(tuple(int(t==a) for t in range(4)) if i==j else tuple(v//k for v in w) for i,(w,A) in enumerate(T)))
    return tuple(rays),tuple(tuple(A) for w,A in T)

def double(line):
    a,b,c,k,*rows=map(int,line.split())
    assert len(rows)==k
    H=tuple(tuple(j for j in range(24) if m>>j&1) for m in (a,b,c))
    return tuple(tuple(tuple(int(j==i) for j in range(4)) for i in (x//16,x//4%4,x%4)) for x in rows),H

def cone(rays,order):
    return tuple(tuple(tuple(sum(rays[a][i][j] for a in idx) for j in range(4)) for i in range(3)) for idx in order)

@lru_cache(8)
def geometry(rays,mode):
    k=len(rays)
    h=tuple(sum(t[0]) for t in rays)
    assert all(sum(row)==u for t,u in zip(rays,h) for row in t)
    # Encode formal coordinate vectors exactly in base 64.
    def encode(v):return sum(t<<(6*i) for i,t in enumerate(v))
    @lru_cache(None)
    def valid(x):
        if x==0:return True
        for i in range(k):
            d=(x+32)%64-32
            if d>0:return True
            x=(x-d)//64
        assert not x
        return False
    nonneg=lambda x:not valid(-x) or x==0
    W=tuple(tuple(encode([r[i][j] for r in rays]) for j in range(4)) for i in range(3))
    D=[tuple(tuple(w[i] for i in g[1:]) for w in W) for g in G]
    origins={d for t in D for d in t}
    origins.add((0,0,0))
    keep=set(origins)
    H=encode(h)
    if mode in ('tiny','cube','slice','axis','edge','mins','fiber','ends','trace'):
        V={x for w in origins for x in w if x!=H}
        bits={1<<(6*i) for i in range(k)}
        spec=V|{a-b for a in V for b in V if a>b}
        if mode in ('tiny','mins'):spec=bits|{0}
        if mode in ('ends',):spec=V|bits|{max(0,b-a) for a in V for b in V}
        for x in product(spec,repeat=3):
            if not nonneg(H-sum(x)):continue
            if mode=='edge' and 0 not in x:continue
            if mode=='axis' and x.count(0)<2:continue
            keep.add(x)
        if mode in ('slice','axis','edge','mins','fiber','ends','trace'):
            for x in list(keep):
                if mode=='fiber' and 0 not in x:continue
                for d in origins:
                    if mode in ('trace','ends') and H in d:continue
                    keep.add(add(x,d))
    if mode in ('join','pair','atom','one','axe','base','near','plus'):
        for v in origins:
            for w in origins:
                x=tuple(max(a-b,0) for a,b in zip(v,w))
                if not all(map(nonneg,x)) or not nonneg(H-sum(x)):continue
                keep.add(x)
                if mode!='base':keep.add(add(x,w))
        if mode in ('atom','axe','one','near','plus'):
            V={x for w in origins for x in w}
            for c in V|{v-w for v in V for w in V if v>w}:
                for i in range(3):
                    v=tuple(c*int(j==i) for j in range(3))
                    if mode not in ('axe','near') and all(map(nonneg,v)) and nonneg(H-sum(v)):keep.add(v)
            if mode in ('one','atom','near','plus'):
                for i in range(k):
                    for j in range(3):
                        v=tuple((1<<(6*i))*int(t==j) for t in range(3));keep.add(v)
                        if mode!='atom':keep.update(add(v,w) for w in origins)
        if mode in ('pair','plus'):
            keep.update(add(v,w) for v in origins for w in origins)
    if mode in ('two','step','small','three'):
        chosen=set(keep)
        for steps in range(2 if mode=='three' else 1):
            other=set()
            for x in chosen:
                for T in D:
                    for d in T:
                        y=tuple(u-v for u,v in zip(x,d))
                        if not all(map(nonneg,y)):continue
                        for f in T:
                            z=tuple(u+v for u,v in zip(y,f))
                            if nonneg((H if mode=='small' else 2*H)-sum(z)):other.add(z)
            chosen=other-keep
            keep.update(other)
    if mode in ('two','mid','grid','all','outer','wide','triple','stretch'):
        assert mode in ('two','mid','grid','all') or min(rays[0][2])>0
        if mode=='wide':bound=tuple(2*u+1 for u in h)
        elif mode=='stretch':bound=tuple(3*u if i==0 else 2*u for i,u in enumerate(h))
        else:bound=tuple((3 if mode=='triple' else 2 if mode in ('all','outer') else 1)*u for u in h)
        for t in product(*(tetra(u) for u in bound)):
            x=tuple(encode(v) for v in list(zip(*t))[1:]);keep.add(x)
        if mode in ('mid','outer'):
            for x in list(keep):
                keep.update(add(x,f) for f in origins)
    if isinstance(mode,tuple):
        keep=set(mode)
        for x in keep:
            assert len(x)==3 and all(y>=0 for y in x)
            assert all(y<1<<(6*k) for y in x)
            for i,hi in enumerate(h):
                assert sum((y>>(6*i))%64 for y in x)<=(3 if min(rays[0][2])>0 else 2)*hi
    rows=sorted(keep)
    m=len(rows)
    index={x:i for i,x in enumerate(rows)}
    moves={}
    for x in rows:
        for g,T in enumerate(D):
            for d in T:
                y=tuple(u-v for u,v in zip(x,d))
                if all(map(valid,y)) and (y,g) not in moves:
                    moves[y,g]=tuple(index.setdefault(tuple(u+v for u,v in zip(y,f)),len(index)) for f in T)
    return m,len(index),[(g,v) for (y,g),v in moves.items()],rows

@lru_cache(None)
def labels(H):
    return [[tuple(M[p][g] for p in a) for a in H] for g in range(24)]

def sat(rays,H,mode):
    m,n,moves,_=geometry(rays,mode)
    lab=labels(H)
    rows=[[] for i in range(24*n)]
    for i,(g,d) in enumerate(moves,1):
        for x,B in zip(d,lab[g]):
            for b in B:rows[24*x+b].append(i)
    for row in rows[:24*m]:yield row
    for row in rows:
        for a,b in combinations(row,2):yield [-a,-b]

def solve(data,mode,cap=5000):
    from pysat.solvers import Solver
    with Solver(name='g4',bootstrap_with=sat(*data,mode)) as s:
        s.conf_budget(cap)
        a=s.solve_limited()
        return a,s.accum_stats()['conflicts']

if __name__=='__main__':
    f=sys.argv[1]
    gen=double if 'dbl' in f else single
    rows=[l for l in open(f) if not sys.argv[2].isdigit() or len(gen(l)[0])==int(sys.argv[2])]
    for mode in sys.argv[3:]:
        t=time.time();cnt=Counter();save=[];nr=0
        for l in rows:
            a,c=solve(gen(l),mode)
            nr+=c;cnt[a]+=1
            if a!=False:save.append(l)
            if sum(cnt.values())%100==0:print(mode,len(rows),cnt,nr,round(time.time()-t,3),flush=True)
        print('FINAL',mode,len(rows),cnt,nr,round(time.time()-t,3),flush=True)
        rows=save
        open(f+'.'+sys.argv[2]+'.'+mode,'w').writelines(rows)
