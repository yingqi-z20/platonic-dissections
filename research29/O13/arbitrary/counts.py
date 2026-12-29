from axes import *
from collections import Counter
from itertools import combinations

def losses(C):
    b=sum(v[0]for v in C)
    for n in combinations_with_replacement(range(9),3):
        if sum(n)*b>=48:continue
        from itertools import permutations
        for y in set(permutations(n)):
            W=tuple(8-dot(x,y)for x in C)
            if min(W)>=0:yield W

def cone(C,m):
    # Choose coordinates on the column space injective on its span.
    r=3 if any(dot(x,cross(y,z))for x,y,z in combinations(C,3))else 2
    for U in combinations(range(6),r):
        x,y,*t=[C[i] for i in U]
        if (dot(x,cross(y,t[0]))if r==3 else any(cross(x,y))):break
    def project(w):
        return tuple(w[i]for i in U)+(0,)*(3-r)
    L=[project(w)for w in losses(C)if all(not x or y for x,y in zip(w,m))]
    v=project(m)
    def reduce(x):
        k=gcd(*x)
        return tuple(u//k for u in x)
    L=list({reduce(w)for w in L})
    if reduce(v)in L:return True
    # A conic combination of at most r independent vectors suffices.
    for x,y in combinations(L,2):
        u=cross(x,y)
        if any(u) and dot(v,u)==0 and dot(cross(x,v),u)>=0 and dot(cross(v,y),u)>=0:return True
    if r==2:return False
    for x,y,z in combinations(L,3):
        d=dot(x,cross(y,z))
        if not d:continue
        if dot(v,cross(y,z))*d>0 and dot(x,cross(v,z))*d>0 and dot(x,cross(y,v))*d>0:return True
    return False
