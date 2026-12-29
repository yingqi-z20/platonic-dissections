"""Exhaustively verify the local edge rule at one intermediate site."""
from itertools import permutations,combinations,product
from collections import Counter
from math import prod
def edges():
    result={}
    for g in permutations(range(4)):
        i,k,p,l=(g.index(v) for v in (0,2,3,1))
        parity=sum(a>b for a,b in combinations(g,2))%2
        result.setdefault((i,k),[]).append(2*l+parity)
    E=[tuple(sorted(e)) for _,e in sorted(result.items())]
    assert len(set(E))==12==len(E)
    assert all(a//2!=b//2 and (a+b)%2==1 for a,b in E)
    return E
def orient(e):
    # Count all orientations realizing each pattern of occupied opposite pairs.
    out=Counter()
    for z in product(*e):
        m=sum(1<<b for b in set(z))
        if len(set(z))==len(z) and ((m^(m>>1))&85)==0:out[m]+=1
    return out
def parts(e):
    cc=[1<<a for a in range(8)]
    for a,b in e:
        mask=cc[a]|cc[b]
        for k in range(8):
            if mask>>k&1:cc[k]=mask
    return [(m,sum(m>>a&1 for a,b in e)) for m in sorted(set(cc))]
def classify(e):
    out=Counter()
    p=parts(e)
    for v in range(16):
        m=sum(3<<(2*j) for j in range(4) if v>>j&1)
        if all((m&s).bit_count()==k for s,k in p):out[m]=1<<sum(s.bit_count()==k for s,k in p)
    return out
def check():
    E=edges();print('ordered pairs i,k',E)
    total=Counter();by=Counter();maximum=Counter();valid=0
    for m in range(1<<12):
        e=[x for i,x in enumerate(E) if m>>i&1]
        a=classify(e)
        assert a==orient(e)
        if not a:continue
        valid+=1
        total[len(e)//2]+=1
        maximum[len(a)]+=1
        for occ,w in a.items():by[occ,w]+=1
    print('possible edge masks',valid,sorted(total.items()))
    print('number of possible endpoint sets per mask',sorted(maximum.items()))
    for i in range(5):
        S=[(x,y) for x,y in by if x.bit_count()==2*i]
        C={tuple(sorted((k,v) for (u,k),v in by.items() if u==x)) for x,y in S}
        assert len(C)==1
        table=next(iter(C))
        print(i,'active pairs, one endpoint set',table,'orientations',sum(a*b for a,b in table))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions on')
    check()
