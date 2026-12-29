"""Find small contradictory subgrids of a symbolic corner."""
from orderedproof import *
from pysat.solvers import Solver
import random

def extract(data,mode,tries=2):
    rays,H=data
    m,n,moves,rows=geometry(rays,mode)
    z=len(moves)
    with Solver(name='g4') as s:
        for i,c in enumerate(sat(rays,H,mode)):
            if i<24*m:c=c+[-(z+1+i//24)]
            s.add_clause(c)
        fixed=list(range(z+1,z+1+m))
        s.conf_budget(50000)
        if s.solve_limited(assumptions=fixed) is not False:return None
        t=s.get_core()
        if not t:raise RuntimeError('nonempty core expected')
        rng=random.Random(177)
        for j in range(tries):
            rng.shuffle(t)
            res=s.solve(assumptions=t)
            assert not res
            t=s.get_core()
        return tuple(sorted(rows[i-z-1] for i in t))

def prove(data,subset):
    with Solver(name='g4',bootstrap_with=sat(*data,subset),with_proof=True) as s:
        if s.solve():return None
        proof=[t.strip() for t in s.get_proof() if not t.startswith('d')]
        if not proof or proof[-1]!='0':proof.append('0')
        return proof

def case(l):
    return tuple(sum(T[0]) for T in parse(l)[0])

def search(i,l,tables,modes):
    data=parse(l)
    key=case(l)
    table=tables.setdefault(key,[])
    for j in range(min(8,len(table))):
        core=table[j]
        proof=prove(data,core)
        if proof is not None:
            table.insert(0,table.pop(j))
            return core,proof,'cache'
    for mode in modes:
        if mode in ('all','wide','stretch','triple') and len(key)>2:continue
        core=extract(data,mode)
        if core is None:continue
        if len(core)>30:core=extract(data,core,5)
        proof=prove(data,core);assert proof is not None
        table.insert(0,core)
        return core,proof,mode
    return None,None,'todo'

if __name__=='__main__':
    f=sys.argv[1];start=time.time();tables={};stats=Counter()
    rows=open(f).readlines()
    selected=list(map(int,sys.argv[2:]))
    for i in selected:
        l=rows[i];t0=time.time()
        c,p,m=search(i,l,tables,('base','grid','mins','mid','all'))
        print(i,case(l),m,len(c or []),len(p or []),round(time.time()-t0,2),flush=True)
        if c is not None:
            open(f'tmp/probe{i}.tpl','w').write(repr(c))
            print(list(c)[:10],flush=True)
