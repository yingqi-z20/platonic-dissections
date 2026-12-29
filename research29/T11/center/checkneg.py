"""Check local contradictions by reverse unit propagation, standard library only."""
from pathlib import Path
from collections import defaultdict
from fractions import Fraction
from negative import read_points
def check(path):
    t,P=read_points(path)
    n,cls,nb=t.formula(P)
    units=[];seen=defaultdict(list)
    def add(c):
        assert all(0<abs(i)<=n for i in c)
        if len(c)==1:units.append(c[0])
        for i in c:seen[i].append(c)
    def conflict(c):
        state=set()
        todo=units+[-i for i in c]
        while todo:
            v=todo.pop()
            if v in state:continue
            if -v in state:return True
            state.add(v)
            for d in seen[-v]:
                u=0
                for h in d:
                    if -h not in state:
                        if u:break
                        u=h
                else:
                    if not u:return True
                    todo.append(u)
        return False
    for c in cls:
        assert c
        add(c)
    for step,line in enumerate(path.with_suffix('.rup').read_text().splitlines(),1):
        c=list(map(int,line.split()))
        assert c.pop()==0 and 0 not in c
        assert conflict(c),(path,step)
        if not c:
            print(t.lo,t.hi,'lower',t.n,'upper',t.maxn,'sites',len(P),'B vars',nb,'vars',n,'clauses',len(cls),'steps',step,'contradiction verified')
            return t.lo,t.hi,t.n,t.maxn
        add(c)
    raise AssertionError('no empty clause')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('run without -O')
    spans={check(f) for f in sorted(Path(__file__).with_name('cert').glob('neg*.dat'))}
    a,b=Fraction(1,3),Fraction(1,2)
    for u,v in ((a,b),(b,b),(b,Fraction(1))):
        low=tuple(17*j.denominator+2*j.numerator for j in (u,v))
        assert (u,v,low,None) in spans
    for n,last in ((55,55),(66,66),(69,None)):
        assert (a,a,(n,n),last) in spans
