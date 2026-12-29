"""Independent finite obstruction for a common debit index at every pairing."""
from itertools import permutations,combinations,product
from collections import defaultdict
from pathlib import Path
def rowkeys():
    # Index i is the debit, k its partner, p the extra lambda, l the direction.
    V=sorted((a,b,c) for a,b,c in product(range(5),repeat=3) if a+b+c<=4)
    rows=defaultdict(list)
    for v in V:
        for i,k,p,l in permutations(range(4)):
            u=tuple(r-(p==j) for j,r in enumerate(v,1))
            if min(u)<0:continue
            odd=sum(x>y for x,y in combinations((i,k,p,l),2))%2
            rows[('B',v,l,odd)].append((u,i,k,p,l))
            if sum(u)<=3:rows[('S',u,i,k)].append((u,i,k,p,l))
    for v in V:
        for l in range(4):
            for o in range(2):
                yield ('B',v),rows[('B',v,l,o)]
        if sum(v)<=3:
            for i in range(4):
                for k in range(4):
                    if k!=i:
                        z=rows[('S',v,i,k)];assert len(z)==2
                        yield (('S',v,i) if i or min(v)>0 else None),z
def generate():
    key={};clauses=[]
    def var(k):
        if k not in key:key[k]=len(key)+1
        return key[k]
    for opt,row in rowkeys():
        v=[var(g) for g in row]
        if opt:v.append(-var(opt))
        assert v
        clauses.append(v)
        for a,b in combinations(v,2):clauses.append([-a,-b])
    return key,clauses
def write(path):
    from pysat.solvers import Solver
    _,c=generate()
    with Solver(name='g4',bootstrap_with=c,with_proof=True) as q:
        assert q.solve() is False
        P=[s for s in q.get_proof() if not s.startswith('d')]
        if not P or P[-1].strip()!='0':P.append('0')
        path.write_text('\n'.join(P)+'\n')
def verify(path):
    k,c=generate();n=len(k);m=len(c)
    for j,line in enumerate(path.read_text().splitlines(),1):
        z=list(map(int,line.split()))
        assert z.pop()==0 and all(0<abs(t)<=n for t in z)
        s={-v for v in z}
        while True:
            initial=len(s)
            for row in c:
                if any(v in s for v in row):continue
                a=[v for v in row if -v not in s]
                if not a:break
                if len(a)==1:s.add(a[0])
            else:
                assert initial!=len(s),j
                continue
            break
        if not z:
            print('rows',len(list(rowkeys())),'variables',n,'clauses',m,'RUP',j,'contradiction verified')
            return
        c.append(z)
    raise AssertionError('missing empty clause')
if __name__=='__main__':
    import sys
    if not __debug__:raise RuntimeError('keep assertions on')
    path=Path(__file__).with_name('cert')/'split.rup'
    if sys.argv[1:]==['generate']:write(path)
    verify(path)
