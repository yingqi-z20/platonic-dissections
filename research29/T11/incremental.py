"""Heal a finite set of holes by solving a near-vertex exact cover with two kinds of open terminals."""
from itertools import combinations
from edgecheck import D
from pysat.solvers import Solver
import time,sys
K=108
def key(i,j,k):return (i*K+j)*K+k
def coord(u):return u//K//K,u//K%K,u%K
def read(src,v,T):
    codes=open(src,'rb').read().strip()
    assert not set(codes)-set(b'.?ABCDEFGHIJKLMNOPQRSTUVWX')
    points=[];original={};frozen={};offset={};t=0
    for u in range(K**3):
        n=1 if codes[t]==46 else 3
        if sum(coord(u))<=T+7:original[u]=codes[t:t+n];offset[u]=t
        t+=n
    assert t==len(codes)
    return codes,original,offset
def grow(src,dst,peak,T,R,w,budget,start,floor,solver):
    now=time.monotonic();clock=lambda:round(time.monotonic()-now,2)
    onlyB=w<0;w=abs(w)
    shift=[tuple(t for i,t in enumerate(d) if i!=peak) for d,c,a,b in D]
    ds=[key(*z) for z in shift]
    codes,orig,offset=read(src,peak,T)
    V={u:i+1 for i,u in enumerate(u for u in orig if floor<=sum(coord(u))<=T)}
    port={u for u in V if sum(coord(u))>=R and min(coord(u))>=w}
    lock={};sel=set()
    for u,row in orig.items():
        if len(row)==1:continue
        for j,h in enumerate(row):
            if h==63:continue
            g=h-65;y=u+ds[g];_,_,a,b=D[g];assert a==j
            if u in V and y in V:sel.add((u,g))
            if u in V and y not in V:lock[u,a]=g
            if u not in V and y in V:lock[y,b]=g
    print('width',w,'R',R,'T',T,'sites',len(V),'optional',len(port),'pins',len(lock),'start',clock(),flush=True)
    # x[u] has positive sign if this is B. Default to the reference packing.
    bvar={u:t*(-1 if orig[u]==b'.' else 1) for u,t in V.items()}
    warm=[]
    choices=[];first=len(V);var=first+R-start
    assert 0<start<R<=T-7 and not onlyB
    assert T<=96
    def clauses():
        nonlocal var
        incoming={}
        def put(i,lst):
            u,j=i
            z=bvar[u]*(1 if j<3 else -1)
            if i in lock:
                assert not lst
                yield [-z]
            else:
                if u not in port:
                    d=sum(coord(u))
                    if d>=start and min(coord(u))>=w:
                        yield lst+[z,first+1+d-start]
                    else:yield lst+[z]
                for p in lst:yield [-z,-p]
                for p,q in combinations(lst,2):yield [-p,-q]
        for u in V:
            x=coord(u);ax=[[],[],[]]
            if min(x)<2:yield [-bvar[u]]
            for g,(d,_,a,b) in enumerate(D):
                y=u+ds[g]
                if y not in V or (not onlyB and y in port and u in port):continue
                if (u,a) in lock or (y,b) in lock:continue
                i,j,k=shift[g]
                if min(i+x[0],j+x[1],k+x[2])<2:continue
                var+=1
                lit=-var if (u,g) in sel else var
                ax[a].append(lit);incoming.setdefault((y,b),[]).append(lit)
                choices.append((u,g,lit))
            for a in range(3):yield from put((u,a),ax[a])
        for y in V:
            if min(coord(y))>=2:
                for b in range(3,11):
                    yield from put((y,b),incoming.pop((y,b),[]))
        assert not incoming
    with Solver(name=solver,bootstrap_with=clauses()) as s:
        print('vars',var,'clauses',s.nof_clauses(),'time',clock(),flush=True)
        seed=list(range(-1,-first-1,-1))+list(range(first+1,first+1+R-start))+list(range(-1-first-R+start,-1-var,-1))
        s.set_phases(seed)
        def save(m,r):
            test=lambda i:m[abs(i)-1]==i
            rows={u:bytearray(b'.' if test(bvar[u]) else b'???') for u in V}
            for (u,j),g in lock.items():
                if j<3:rows[u][j]=65+g
            for u,g,t in choices:
                if test(t):rows[u][D[g][2]]=65+g
            p=0
            with open(dst,'wb') as f:
                for u in V:
                    f.write(codes[p:offset[u]]);f.write(rows[u]);p=offset[u]+len(orig[u])
                f.write(codes[p:]+b'\n')
            with open(dst+'.radius','w') as f:print(r,file=f)
        m=None
        for r in range(start,R+1):
            if r>start:s.add_clause([-first-r+start])
            s.conf_budget(budget)
            ans=s.solve_limited(assumptions=list(range(first+1+r-start,first+1+R-start)))
            print('required',r,'sat',ans,'stats',s.accum_stats(),'sec',clock(),flush=True)
            if not ans:
                if m:save(m,r-1)
                return
            m=s.get_model()
            if r%5==0 or r==R:save(m,r)
if __name__=='__main__':grow(*sys.argv[1:3],*map(int,sys.argv[3:10]),sys.argv[10])
