"""Learn alternating-tree clauses from a local partial solution, with phase reuse."""
import ctypes as C,sys,time,random
from pysat.solvers import Solver
def run(args):
    n,v,r,src,dst,seconds,radius,limit,core,seed=args
    n,v,r,seconds,radius,limit,seed=map(int,(n,v,r,seconds,radius,limit,seed))
    lib=C.CDLL('tmp/learn.dylib')
    lib.initL(n,v,r,src.encode(),radius,limit,(core if core!='-' else '').encode(),seed)
    rng=random.Random(seed)
    def count():return [lib.countsL(k) for k in range(4)]
    data=(C.c_int*(12*lib.countsL(4)+1000000))()
    ids={};name=[None];color=[0];learned=set()
    def id_(x):
        t=abs(x)
        if t not in ids:
            ids[t]=len(name);name.append(t);color.append(lib.colorL(t))
        a=ids[t]
        return a if x>0 else -a
    start=time.time();score=1e9;nextlog=0;lastglobal=0;round=0;last=0
    with Solver(name='cd19') as s:
        while True:
            size=lib.fillL(data,limit)
            t=time.time()-start
            a,b,u,w=count()
            if not u+w or t>seconds or t>lastglobal+35:
                lib.rematchL(8);lastglobal=time.time()-start
                size=lib.fillL(data,limit);a,b,u,w=count()
            i=0;bad=[];D=[];goals=[]
            while i<size:
                p,k,tree,dist=data[i:i+4];i+=4
                row=[]
                while data[i]:
                    x=data[i];i+=1;row.append(id_(x))
                i+=1
                assert all(color[abs(x)]!=(x>0) for x in row)
                key=tuple(row)
                if key not in learned:s.add_clause(row);learned.add(key)
                bad.append(key);D.append((dist,tree))
            value=u+w+.034*b+.16*(b-a)/11
            if value<score:
                score=value;lib.saveL((dst+'.best').encode())
            if t>nextlog or t>seconds or not bad:
                print('round',round,'t',round2(t),'free',a,b,'hard',u,w,'score',round2(value),'nvars',len(ids),'clauses',len(learned),'maxdist',max(D,default=None),'flips',last,flush=True);nextlog=t+4
            if not bad or t>seconds:break
            # Preserve current labels, releasing only variables in a conflicting core.
            base=[i if color[i] else -i for i in range(1,len(name))]
            rng.shuffle(base)
            s.set_phases(base)
            active=set()
            for row in bad:
                if any(abs(x) in active for x in row):continue
                active.add(abs(rng.choice(row)))
            for attempt in range(120):
                fixed=[x for x in base if abs(x) not in active]
                if attempt==119:fixed=[]
                s.conf_budget(30000);res=s.solve_limited(assumptions=fixed)
                if res is not False:break
                c=s.get_core()
                if not c:break
                rng.shuffle(c)
                for x in c[:1+attempt//6]:active.add(abs(x))
            if not res:print('stalled',res,'vars',len(active),flush=True);break
            model=s.get_model()
            assert len(model)==len(ids)
            diff=[i for i in range(1,len(name)) if (model[i-1]>0)!=color[i]]
            rng.shuffle(diff)
            for t0,i in enumerate(diff):
                data[t0]=name[i]*(1 if model[i-1]>0 else -1);color[i]^=1
            last=lib.applyL(data,len(diff));lib.commitL()
            assert last==len(diff)
            round+=1
    lib.rematchL(9);lib.saveL((dst+'.last').encode())
    print('final',count(),flush=True)
def round2(t):return round(t,3)
if __name__=='__main__':run(sys.argv[1:])
