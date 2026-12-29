"""Formal sites and local Boolean conditions, with free A boundary."""
from check import *
from itertools import combinations_with_replacement
from functools import lru_cache

def forbid(x,ends,side):
    return any(all(hi+a*s+b*l<=4*s*side for s,l,lo,hi in ends) for a,b in x)
def shift(x,d,sign):
    return tuple((a+sign*u,b+sign*v) for (a,b),(u,v) in zip(x,d))
def reps(ends,K,r):
    out=set()
    for k in range(4):
        lo0=min(((-lo-4*K*l+r*l)//(4*s)) for s,l,lo,hi in ends)-2
        abot=lo0+(k-lo0)%4
        pp=[]
        for a in range(abot,-3*abot+1,4):
            for b in range(-K,K+1):
                if all(lo+4*a*s+(4*b-r)*l>0 for s,l,lo,hi in ends):
                    pp.append((4*a,4*b-r))
        S=set(pp)
        for x,y,z in combinations_with_replacement(pp,3):
            w=tuple(-sum(j) for j in zip(x,y,z))
            if w in S and w>=z:out.add((x,y,z,w))
    return sorted(out)

def formula(ends,reps,explicit=False):
    for x in reps:
        assert len(x)==4 and all(sum(k)==0 for k in zip(*x))
        assert all(lo+a*s+b*l>0 for a,b in x for s,l,lo,hi in ends)
    U=sorted(set(reps)) if explicit else sorted({p for x in reps for p in permutations(x)})
    D=list(moves())
    @lru_cache(None)
    def blocked(c,t):
        a,b=c
        return all(hi+a*s+b*l<=4*s*t for s,l,lo,hi in ends)
    ok=lambda x,t: not any(blocked(c,t) for c in x)
    Y={x for x in U if ok(x,1)}
    step={tuple(i for i in e) for a,b,e in D}
    for x in U:
        for d in step:
            y=shift(x,d,1)
            if ok(y,1):Y.add(y)
    B={y:i+1 for i,y in enumerate(sorted(Y))}
    A=defaultdict(list)
    cls=[];top=len(B)
    def atmost(row):
        for a,b in combinations(row,2):cls.append([-a,-b])
    for y,i in B.items():
        h=[[-i] for p in range(8)]
        for a,b,d in D:
            x=shift(y,d,-1)
            if not ok(x,0):continue
            top+=1
            A[x,a].append(top)
            h[b-3].append(top)
            if x in B:cls.append([-B[x],-top])
        for row in h:
            cls.append(row);atmost(row)
    for row in A.values():atmost(row)
    for x in U:
        for p in range(3):
            cls.append(A[x,p]+([B[x]] if x in B else []))
    return top,cls,len(U),len(B)
