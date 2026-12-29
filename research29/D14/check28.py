"""Verify the additional group and separation claims in double28.md."""
import itertools
from check_d14 import N,Z,one,q,I,D,check_hull
from check import G,K,J,A,action,images
from check_proper import U,ix
from verify import neg

def verify():
    assert N%420==0 and N>=10**8
    check_hull(D,I,5,20)
    check_hull(I,D,3,12)
    inversion=tuple(ix[neg(u)]for u in U)
    def minus(g):
        return tuple(inversion[i]for i in g)
    F=G+[minus(g)for g in G]
    assert len(set(F))==120
    assert all(tuple(a[i]for i in b)in F for a,b in itertools.product(F,repeat=2))
    v=set(A)
    stabilizer=[tuple(A.index(action(g,u))for u in A)for g in F if {action(g,u)for u in A}==v]
    assert sorted(stabilizer)==list(itertools.permutations(range(3)))
    assert len({frozenset(action(g,u)for u in A)for g in F})==20
    for g in F:
        assert {action(g,u)for u in I}==I
    assert len(K)==12 and len(J)==2
    for subset in (K,J):
        H=subset+[minus(g)for g in subset]
        for h in range(60):
            inverse=tuple(G[h].index(i)for i in range(len(G[h])))
            new={F.index(tuple(g[i]for i in inverse))for g in H}
            old=set(images(h,subset))
            assert len(new)==len(H) and new==old|{j+60 for j in old}
    print('F: 120 labels, all 6 axis permutations, 24+4 placements, both signs for all 60 arrow choices.')
    # One preoccupied point per transverse 2x2 square needs any two
    # coordinates to include at least one long separation.
    for perm,tau in itertools.permutations(stabilizer,2):
        assert sum(i!=j for i,j in zip(perm,tau))>=2
    for r in (0,5999):
        for t in (70,110,160,108,114,120):
            b=t*N//1000+10*(r+1)
            # -2q <= each E cube offset <= 1 and 0<beta_i<1.
            assert (t-1)*N <= 1000*(b-2)
            assert 1000*(b+2) <= (t+1)*N
            if t in (108,114,120):assert 10*(b-2)>=N and 8*(b+2)<=N
    for k in (1,2):
        for j in range(-2,3):
            assert ((q*Z(k)-Z(j))*(q*Z(k)-Z(j))*Z(25)-one).sign()>0
    print('D28 and I28: all distinct sorting pairs differ on two or three axes; phase bins and hole bounds passed.')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    verify()
