"""Try one new Hall cut at a time and undo unsuccessful updates."""
import ctypes as C,sys,time,random
from pysat.solvers import Solver
def run(args):
    n,v,r,src,dst,seconds,radius,limit,seed=args
    n,v,r,seconds,radius,limit,seed=map(int,(n,v,r,seconds,radius,limit,seed))
    lib=C.CDLL('tmp/repair.dylib')
    lib.initL(n,v,r,src.encode(),radius,limit,b'',seed)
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
    def rows(size):
        assert size>=0
        i=0
        while i<size:
            p,k,tree,dist=data[i:i+4];i+=4
            row=[]
            while data[i]:row.append(id_(data[i]));i+=1
            i+=1
            yield tuple(row)
    def scores():
        a,b,u,w=count()
        return u+w+.006*b+.105*(b-a)/11
    def hit(c):return any(color[abs(x)]==(x>0) for x in c)
    start=time.time();lastglobal=0;nextlog=0;rounds=0;steps=0;accepted=0
    best=1e9;recent=[];stored=[]
    while True:
        bad=list(rows(lib.fillL(data,limit)))
        assert all(not hit(c) for c in bad)
        t=time.time()-start
        if t-lastglobal>50 or not bad:
            lib.rematchL(7);lastglobal=time.time()-start
            bad=list(rows(lib.fillL(data,limit)))
        score=scores()
        if score<best:
            best=score;lib.saveL((dst+'.best').encode())
        if t>nextlog or t>=seconds or not bad:
            print('round',rounds,'iter',steps,'accepted',accepted,'t',round(t,2),'free hard',count(),'score',round(score,2),'labels',len(ids),'clauses',len(learned),flush=True)
            nextlog=t+5
        if t>=seconds or not bad:break
        rounds+=1
        goals=[c for c in bad if c not in recent] or bad
        target=rng.choice(goals);recent.append(target)
        if len(recent)>5:recent.pop(0)
        with Solver(name='g4') as s:
            s.add_clause(target)
            # All cuts true in this state are protected at first.
            if len(stored)>20000:
                stored=stored[-12000:];learned=set(stored)
            for c in stored:
                if hit(c):s.add_clause(c)
            allowed={abs(rng.choice(target))}
            preferred=[0]+[i if color[i] else -i for i in range(1,len(name))]
            prev=[];candidates=0
            for iteration in range(250):
                steps+=1
                if len(preferred)<len(name):preferred.extend(i if color[i] else -i for i in range(len(preferred),len(name)))
                s.set_phases(preferred[1:])
                while True:
                    fixed=[x for x in preferred if x and abs(x) not in allowed]
                    s.conf_budget(3000);res=s.solve_limited(assumptions=fixed)
                    if res is not False:break
                    c=s.get_core()
                    if not c:break
                    allowed.add(abs(rng.choice(c)))
                    if len(allowed)>300:break
                if not res:break
                model=s.get_model()
                diff=[i for i in allowed if i<=len(model) and (model[i-1]>0)!=color[i]]
                if not diff:break
                rng.shuffle(diff)
                for t0,i in enumerate(diff):data[t0]=name[i]*(1 if model[i-1]>0 else -1)
                assert lib.applyL(data,len(diff))==len(diff)
                now=scores()
                if now<=score-.02 or (now<=score+.01 and rng.randrange(5)==0):
                    for i in diff:color[i]^=1
                    lib.commitL();accepted+=1;break
                size=lib.trialL(data,limit,len(data))
                lib.resetL()
                failures=0
                for c in rows(size):
                    if c not in learned and hit(c):
                        s.add_clause(c);stored.append(c);learned.add(c);failures+=1
                if not failures:
                    s.add_clause([preferred[i] for i in diff])
                    candidates+=1
                    if candidates>10:break
    lib.rematchL(10);lib.saveL((dst+'.last').encode())
    print('final',count(),flush=True)
if __name__=='__main__':run(sys.argv[1:])
