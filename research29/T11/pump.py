"""Generate two necessary activation constraints for the bulk pattern."""
from bulkgraph import *
V=(0,0,0,0)
def add(x,y):return tuple(i+j for i,j in zip(x,y))
def sub(x,y):return tuple(i-j for i,j in zip(x,y))
def color(x):return sum(i*j for i,j in enumerate(x))%11
def placements(u,c):
    assert c in (0,2)
    q=3 if c==0 else 10
    f=ab[0,inv[q,0][1]]
    assert (q+ph[f])%11==c
    p=sub(u,d(f))
    yield [(add(u,d(g)),B[g]) for g in range(24) if A[g]==0]
    yield [(p,-1)]+[(add(p,d(g)),B[g]) for g in range(24) if A[g]==0 and g!=f]
def rev(z,e):
    for c in (0,2):
        s,t=placements(V,c)
        for a,b in [(s,t),(t,s)]:
            for pos,h in a:
                u=sub(z,pos)
                if (e-color(pos))%11!=c:continue
                for pos2,h2 in b:yield add(u,pos2),u,c,h,h2
def simple():
    for e in range(3,11):
        by=collections.defaultdict(list)
        for z,u,c,h,h2 in rev(V,e):
            if (e+color(z))%11 not in C:by[z].append((u,c,h,h2))
        print(e,collections.Counter(map(len,by.values())))
        for z,r in by.items():
            if len(r)>=3:print(e,z,r)
if __name__=='__main__':simple()
