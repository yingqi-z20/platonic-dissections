"""RUP proof replay after testing all weak orders of the nonzero coordinates."""
from symbolic import *
from proofs import RUP

def parse(line):
    a,b,c,j,v,w,*order=map(int,line.split())
    H=tuple(tuple(i for i in range(24) if m>>i&1) for m in (a,b,c))
    rays=[]
    for k in range(1,max(order)+1):
        u=[None]*3
        u[j]=tuple(int(t>=k) for t in order)
        size=sum(u[j])
        for z,t in zip((j+1,j+2),(v,w)):u[z%3]=tuple(size*int(i==t) for i in range(4))
        rays.append(tuple(u))
    return tuple(rays),H

def generate(file,cert):
    from pysat.solvers import Solver
    start=time.time();total=0;stats=Counter()
    with open(file) as f,open(cert,'w') as out,open(cert+'.todo','w') as todo:
        for index,line in enumerate(f):
            args=parse(line)
            for mode in ('sparse','step'):
                with Solver(name='g4',bootstrap_with=sat(*args,mode),with_proof=True) as sol:
                    if not sol.solve():
                        proof=[p.strip() for p in sol.get_proof() if not p.startswith('d')]
                        if not proof or proof[-1]!='0':proof.append('0')
                        print('p',index,mode,file=out)
                        for p in proof:print(p,file=out)
                        stats[mode]+=1;total+=len(proof)
                        break
            else:todo.write(line);stats['left']+=1
            if index%200==0:print(index,stats,total,round(time.time()-start,2),flush=True)
        print('done',stats,total,round(time.time()-start,2),flush=True)
def replay(file,cert):
    count=0;total=0;stats=Counter()
    with open(file) as f,open(cert) as inp:
        for index,line in enumerate(f):
            p,i,mode=inp.readline().split()
            assert p=='p' and int(i)==index and mode in ('sparse','step')
            args=parse(line)
            n=len(geometry(args[0],mode)[2])
            rup=RUP(sat(*args,mode),n)
            for s in inp:
                row=list(map(int,s.split()))
                assert row.pop()==0 and all(0<abs(z)<=n for z in row)
                assert rup.check(row),(index,total,row)
                total+=1
                if not row:break
                rup.add(row)
            else:raise RuntimeError('missing contradiction')
            stats[mode]+=1;count+=1
        assert not inp.read().strip()
    print('configurations',count,'sparse',stats['sparse'],'step',stats['step'],'RUP steps',total,'verified')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('verification requires assertions')
    mode,file,cert=sys.argv[1:]
    if mode=='generate':generate(file,cert)
    elif mode=='verify':replay(file,cert)
    else:raise ValueError('bad mode')
