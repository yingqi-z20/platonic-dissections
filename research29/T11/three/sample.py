from frontier import *
from random import Random
def concrete(line,seed=11):
    W,H,h=data(line)
    rng=Random(seed)
    p=[rng.randrange(1000000,1000000000) for _ in h]
    return data(line,[p])
if __name__=='__main__':
    rows=open('tmp/norm.list').readlines();seed=int(sys.argv[1])
    for i in map(int,sys.argv[2:]):
        d=concrete(rows[i],seed);s=Front(d);t=time.time()
        core=s.solve(600,500,0)
        print(i,len(s.rows),len(s.by),len(core or []),round(time.time()-t,2),flush=True)
