"""Finite orientation counts for the zero-parameter coordinate projection test."""
from itertools import combinations,permutations
from functools import lru_cache
from collections import Counter
import sys
G=list(permutations(range(4)))
def comp(p,q):return tuple(p[i] for i in q)
@lru_cache(None)
def subgroups(n):
    result=[]
    for rest in combinations(G[1:],n-1):
        S=frozenset(rest+(G[0],))
        if all(comp(p,q) in S for p in S for q in S):result.append(S)
    return result
@lru_cache(None)
def cosets(n):
    return {frozenset(comp(p,g) for p in H) for H in subgroups(n) for g in G}
def matrix(S):return tuple(tuple(sum(p[j]==i for p in S) for j in range(4)) for i in range(4))
def det(a):
    return (a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1])
           +a[0][1]*(a[1][2]*a[2][0]-a[1][0]*a[2][2])
           +a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0]))
def test(xs):
    a,b=[int(x) for x in xs[:2]]
    cc=Counter()
    for A in set(map(matrix,cosets(a))):
        for B in set(map(matrix,cosets(b))):
            z=[[A[i][j]+B[i][j]+int(i==j) for j in range(4)] for i in range(4)]
            d=det([[z[i][j]-z[3][j] for j in range(3)] for i in range(3)])
            cc[d]+=1
    print(xs,cc)
if __name__=='__main__':
    for x in ('821','641'):test(x)
