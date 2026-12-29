from sat import *
from random import Random

def shrink(E,U,budget=5000,passes=4,seed=479):
    rng=Random(seed)
    U=sorted(set(U))
    t=time.time()
    for j in range(passes):
        n,cls,nU,nB=formula(E,U,True)
        for i,c in enumerate(cls[-3*nU:]):c.append(-n-i//3-1)
        act=list(range(n+1,n+nU+1))
        with Solver(name='g4',bootstrap_with=cls) as s:
            s.conf_budget(budget)
            res=s.solve_limited(assumptions=act)
            print('pass',j,'var',n,'sites',nU,'B',nB,'result',res,'conflicts',s.accum_stats()['conflicts'],round(time.time()-t,2),flush=True)
            if res is not False:
                if res is True:return None
                if j==0:return None
                break
            act=list(s.get_core())
            if len(act)<800:
                for g in range(2):
                    rng.shuffle(act)
                    for a in act[:]:
                        if a not in act:continue
                        s.conf_budget(80)
                        r=s.solve_limited(assumptions=[b for b in act if a!=b])
                        if r is False:act=list(s.get_core())
            W=sorted(U[k-n-1] for k in act)
            print('minimized',len(W),flush=True)
            if W==U:break
            U=W
    return U

def write(fn,U):
    Path(fn).write_text(''.join(' '.join(map(str,sum(x,())))+'\n' for x in U))
def readu(fn):
    out=[]
    for line in Path(fn).read_text().splitlines():
        v=list(map(int,line.split()));assert len(v)==8
        out.append(tuple(zip(v[::2],v[1::2])))
    return out

def prove(E,U,fn,budget=5000):
    top,cls,nU,nB=formula(E,U,True)
    with Solver(name='g4',bootstrap_with=cls,with_proof=True) as s:
        s.conf_budget(budget);res=s.solve_limited()
        if res is not False:return False
        proof=[l.strip() for l in s.get_proof() if not l.startswith('d')]
        if not proof or proof[-1]!='0':proof.append('0')
        Path(fn).write_text(''.join(p+'\n' for p in proof))
        print('proof',fn,len(proof),'v',top,'cls',len(cls),flush=True)
        return True

def calc(E,k,r,name):
    U=sorted({p for x in reps(E,k,r) for p in permutations(x)})
    W=shrink(E,U)
    if W:
        write(name+'.txt',W);prove(E,W,name+'.rup')
if __name__=='__main__':
    for i,E in enumerate([[(4,1,70,70),(2,1,36,38),(4,3,74,74)],[(3,1,53,54),(2,1,36,38),(3,2,55,56)],[(2,1,36,38)],[(3,1,53,54)],[(3,2,55,56)]]):
        print(i,E,flush=True)
        calc(E,2,2,'tmp/small'+str(i))
