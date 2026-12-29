from flux import *
from path import *
import sys
def check(line):
    M,c,r=flux(line)
    if not r.success:return None
    s,z,p,a,b,f,m,da,db=map(int,line.split())
    t=Pattern(1112)
    t.p=p;t.w=(0,1,a,b);t.C={i for i in range(p) if f>>i&1};t.dc=[t.phase(d) for d in t.D]
    t.chosen=[set() for _ in range(p)]
    for (h,g),v in zip(c,r.x):
        if v>.5:t.chosen[h].add(g)
    t.test(False)
    a,b=testcone(loops(t))
    return a,b,t
if __name__=='__main__':
    for l in Path(sys.argv[1]).read_text().splitlines():
        Q=quality(l)
        if not Q or Q[0]<int(sys.argv[2]):continue
        sol=check(l)
        print(Q[0],l,sol[:2] if sol else None,flush=True)
