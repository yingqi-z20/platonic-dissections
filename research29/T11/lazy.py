"""Incremental exact cover on demand, adding the vertices of new deficient Hall sets."""
import ctypes as C,sys,time,random,os
from pysat.solvers import Solver
from functools import lru_cache
def main(args):
    n,v,r,src,dst,seconds,radius,limit,inner,seed=args
    n,v,r,seconds,radius,limit,inner,seed=map(int,(n,v,r,seconds,radius,limit,inner,seed))
    lib=C.CDLL('tmp/lazy.dylib')
    lib.initL(n,v,r,src.encode(),radius,limit,b'',seed)
    rng=random.Random(seed)
    def count():return [lib.countsL(k) for k in range(4)]
    buf=(C.c_int*3000000)()
    ends=(C.c_int*8)()
    def scan():
        length=lib.scanL(buf,limit,radius+6,len(buf))
        assert length>=0
        i=0;trees=[]
        while i<length:
            k=buf[i];i+=1
            tree=buf[i:i+k];i+=k
            for p in tree[1:]:
                b=lib.mateL(p)
                if b>=0:tree.append(b)
            trees.append(tree)
        return trees
    start=time.time();nextlog=0;best=1e9;cuts=0;step=0
    with Solver(name=os.getenv('SAT','cd19')) as s:
        ids={};V=[];prefs=[];free=set();pinned=[];pos={};sat=set();last=0
        def color(u):
            if u not in ids:
                ids[u]=len(V)+1;V.append(u)
                a=ids[u]*(1 if lib.colorL(u+1) else -1)
                if lib.movableL(u):
                    pinned.append(a)
                    if lib.locL(u+1)<=inner-6:free.add(abs(a))
                else:s.add_clause([a])
                prefs.append(a)
            return ids[u]
        def activate(p):
            if p in sat:return
            sat.add(p)
            u=p//11;k=p%11>=3
            if not lib.movableL(u) and lib.colorL(u+1)!=k:return
            row=[color(u)*(-1 if k else 1)]
            nb=lib.slotL(p,ends)
            for b in ends[:nb]:
                a,z=(b,p) if k else (p,b)
                if b not in pos or p not in pos[b]:
                    ca=color(a//11);cz=color(z//11)
                    q=len(V)+1;V.append(-1)
                    s.add_clause([-q,-ca]);s.add_clause([-q,cz])
                    for w,t in ((p,b),(b,p)):
                        box=pos.setdefault(w,{})
                        for d in box.values():s.add_clause([-q,-d])
                        box[t]=q
                    if lib.mateL(p)==b:prefs.append(q)
                row.append(pos[p][b])
            s.add_clause(row)
        def introduce(trees):
            for T in trees:
                for p in T:
                    activate(p)
                    if os.getenv('WHOLE'):
                        for h in range(11):activate(11*(p//11)+h)
        for i in range(inner+1):
            for j in range(inner-i+1):
                for k in range(inner-i-j+1):
                    u=lib.idxL(i,j,k)
                    for b in range(11):activate(11*u+b)
        trees=scan();lib.commitL();introduce(trees)
        oldsat=-1;active=set();solver_time=0
        print('initial',count(),'required',len(trees),'colors',len(ids),'slots',len(sat),flush=True)
        while time.time()-start<seconds:
            step+=1
            if len(sat)==oldsat:break
            oldsat=len(sat)
            s.set_phases(prefs)
            if step<4:rng.shuffle(pinned)
            for attempt in range(3000):
                t=time.time()
                if t-start>seconds:break
                fixed=[a for a in pinned if abs(a) not in free]
                s.conf_budget(12000)
                res=s.solve_limited(assumptions=fixed)
                solver_time+=time.time()-t
                if res is not False:break
                core=s.get_core()
                if not core:break
                rng.shuffle(core)
                core.sort(key=lambda a:lib.locL(V[abs(a)-1]+1)//5)
                take=int(os.getenv('TAKE','4'))
                for a in core[:take]:free.add(abs(a))
                cuts+=1
            if time.time()-start>seconds:break
            if not res:
                print('stalled',res,'step',step,'free',len(free),'cuts',cuts,'conflicts',s.accum_stats()['conflicts'],flush=True);break
            model=s.get_model()
            diff=[a for a in free if lib.colorL(V[a-1]+1)!=(model[a-1]>0)]
            rng.shuffle(diff)
            for j,i in enumerate(diff):buf[j]=(V[i-1]+1)*(1 if model[i-1]>0 else -1)
            lib.applyL(buf,len(diff));trees=scan()
            a,b,u,w=count()
            value=u+w+.01*b+.08*(b-a)/11
            t=time.time()-start
            if value<best:
                best=value;lib.saveL((dst+'.best').encode())
            if step<8 or t>nextlog or not trees:
                print('iter',step,'seconds',round(t,1),'sat',round(solver_time,1),'cuts',cuts,'vars',len(V),'colors',len(ids),'mobile',len(free),'changed',len(diff),'hard trees',len(trees),'state',a,b,u,w,'score',round(value,1),'best',round(best,1),flush=True);nextlog=t+4
            if not trees:
                lib.commitL();break
            lib.resetL()
            introduce(trees)
        print('end',step,'elapsed',round(time.time()-start,2),'best',best,'active colors',len(free),'slots',len(sat),flush=True)
if __name__=='__main__':main(sys.argv[1:])
