"""A and C built from the same order-three rotation, B any order-four coset."""
from vectors import *
from functools import lru_cache
def geometry():
    C=closure((G.index((2,3,1)),))
    D=sorted({right(C,g) for g in range(48)})
    N=[g for g in range(48)if right(left(g,C),I[g])==C]
    for V,W in combinations(D,2):
       A=tuple(sorted(V+W))
       if len({ev(h,1)for h in A})!=6 or min(left(g,A)for g in N)!=A:continue
       if len([g for g in N if left(g,A)==A])>3:continue
       K=[g for g in N if left(g,A)==A]
       for B in cosets(4):
          if min(left(g,B) for g in K)!=B:continue
          J=[g for g in K if left(g,B)==B]
          for F in D:
             if min(left(g,F)for g in J)!=F:continue
             S=A+B+F
             if parity(S).bit_count()!=3:continue
             yield A,B,F

if __name__=='__main__':
    t,n=map(int,sys.argv[1:])
    Q=list(geometry())
    print('tables',len(Q),file=sys.stderr)
    job('overlap',Q,((p,)for p in trial(t,n)),4)
