from angleproof import *
from ast import literal_eval
from pysat.solvers import Solver
from facets import Facets
import random

def attempt(l,code,pts,shrink=0):
    for step in range(shrink+1):
        n,cs,T=equation(l,code,pts)
        trim=step<shrink
        with Solver(name='g4',bootstrap_with=cs(trim),with_proof=not trim) as s:
            s.conf_budget(30000)
            a=[] if not trim else list(range(n+1,n+len(T)+1))
            if trim:random.Random(2+step).shuffle(a)
            if s.solve_limited(assumptions=a) is not False:return None
            if trim:
                core=s.get_core();assert core
                pts=tuple(T[i-1-n] for i in core)
                continue
            proof=[p.strip() for p in s.get_proof() if not p.startswith('d')]
            if not proof or proof[-1]!='0':proof.append('0')
            return T,proof
def initial():
    for f in sorted(Path('tmp').glob('p*.tpl')):
        if f.stem.startswith(('p645','p1077','p1781','p1748','p1792')):yield f
    yield Path('tmp/h1575.tpl')
def run(full,pending,outfile):
    lines=Path(full).read_text().splitlines()
    data={2:[],3:[]}
    for f in initial():
        k=2 if f.stem.startswith(('p645','h1575')) else 3
        def dec(x):
            a=[]
            for _ in range(k):
                d=(x+32)%64-32;x=(x-d)//64;a.append(d)
            assert not x
            return tuple(a)
        pts=tuple(tuple(dec(v) for v in x) for x in literal_eval(f.read_text()))
        if pts not in data[k]:data[k].append(pts)
    for T in data.values():T.sort(key=len)
    active=[]
    for row in open(pending):
        i,l=row.strip().split(' ',1);i=int(i);assert lines[i]==l;active.append(i)
    cache={}
    start=time.time()
    with open(outfile,'w') as out,open(outfile+'.todo','w') as left:
        for i in active:
            l=lines[i]
            rays,H=parse(l);k=len(rays)
            def test(code):
                m,r=transform(rays,code)
                key=k,code
                for pts in cache.get(key,[]):
                    z=attempt(l,code,pts)
                    if z:return z
                for t in data[k]:
                    pts=tuple(tuple(tuple(sum(a*b for a,b in zip(row,v)) for row in m) for v in x) for x in t)
                    z=attempt(l,code,pts)
                    if z:return z
            def save(code,z):
                if z:
                    T,p=z
                    cache.setdefault((k,code),[]).insert(0,T)
                    print('v',i,code,formatpoints(T),file=out)
                    for row in p:print(row,file=out)
                    out.flush()
                else:print(i,code,l,file=left,flush=True)
            z=test('any')
            if z:save('any',z)
            else:
                for code in orders(k):save(code,test(code))
            print(i,k,round(time.time()-start,3),flush=True)
if __name__=='__main__':run(*sys.argv[1:])
