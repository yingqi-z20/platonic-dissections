"""Check phase-11 interiors, walls, flux identities and residue adjustment."""
from faces import *
from pathlib import Path
from math import gcd
import contextlib,io
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parents[2]/'unbounded'))
import check_t11_wall as old

class Source:
    def __init__(self):
        self.p=11;self.s=2;self.w=(0,1,2,3)
        self.chosen=[set(old.BULK.get(c,())) for c in range(11)]
        self.D=[d[0] for d in old.DARTS]
        self.dc=[d[1]%11 for d in old.DARTS]
class Initial:
    def __init__(self,i,Z):
        self.i=i;self.Z=Z;self.w=old.WIDTH[i]
    def selected(self,h,c,g):return old.selected(self.Z,self.i,h,c,g)
    def isB(self,h,c):return old.is_b(self.i,h,c)
def audit(t,H,k):
    assert k>=max(h.w for h in H)+2*max(abs(v) for d in t.D for v in d)
    # Formula (1) is an integer identity. Count rows by source depth only.
    R=[[sum(d[j] for h in range(k) for c in range(11) for g,d in enumerate(t.D)
            if H[i].selected(h,c,g)) for j in range(4)] for i in range(4)]
    bulk=[t.D[g] for u in t.chosen for g in u]
    C=[[sum(d[i]*d[j] for d in bulk) for j in range(4)] for i in range(4)]
    J=[[R[i][j]+R[j][i]-C[i][j] for j in range(4)] for i in range(4)]
    assert all(J[i][i]%11==0 for i in range(4))
    z=[0,0,0];values=[]
    for i,j in combinations(range(4),2):
        E=Edge(t,H,i,j,k)
        assert E.g==1
        f=3*E.cells-E.deficit(0)
        assert f==J[i][j]
        values.append(f)
        for p,u in enumerate((1,t.w[i]+t.w[j],t.w[i]*t.w[j])):z[p]+=u*f
    assert all(x%11==0 for x in z)
    print('K',k,'F',values,'3M-F mod11',[-x%11 for x in values],'moments /11',[x//11 for x in z])
    return values
def lifts(t):
    # Explicit root-based loops give an upper multiple of the lattice index.
    V=loops(t)|loops(t,0)
    index,full=testcone(V)
    assert full and index==22
    # Check index exactly by the twofold residue that is constant around every walk.
    extra=[]
    for w in product(range(2),repeat=3):
        if not any(w):continue
        u=t.parts[0][0];Q=[u];F={u:0};ok=True
        for a in Q:
            for b,d in t.nxt[a].items():
                v=(F[a]+sum(x*y for x,y in zip(w,d)))%2
                if b in F:ok&=v==F[b]
                else:F[b]=v;Q.append(b)
        if ok:extra.append(w)
    assert len(extra)==1
    print('loops',len(V),'index',index,'full cone',full,'extra mod 2',extra)
def main():
    t=Alt()
    print('net',t.net,'components/available',t.test())
    assert t.test()==([24],60)
    assert len(list(allmatch(t.s,4,t.w,t.C)))==200
    for c,q in enumerate(t.chosen):
        if q:print(c,*sorted(q))
    lifts(t)
    with contextlib.redirect_stdout(io.StringIO()):
        old.check_bulk();Z=[old.check_wall(i) for i in range(4)]
    print('old walls')
    assert all(x%11==0 for x in audit(Source(),[Initial(i,Z) for i in range(4)],52))
    path=Path(__file__).with_name('cert')
    print('new walls before adjustment')
    _,H=faces(85,'a34',path)
    for h in H:h.check()
    audit(t,H,105)
    print('new walls after adjustment')
    _,W=faces(85,'r34',path)
    change=[]
    for u,v in zip(H,W):
        v.check()
        assert u.sign==v.sign
        change.append(sum(len(u.rows[k]-v.rows[k]) for k in u.rows))
    print('changed',change,'sum',sum(change))
    assert sum(change)==17
    assert all(x%11==0 for x in audit(t,W,105))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions on')
    main()
