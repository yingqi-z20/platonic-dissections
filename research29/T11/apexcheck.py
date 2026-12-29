"""Replay a partial tiling of the infinite three-wall corner at vertex 0."""
from itertools import permutations,combinations
import sys,gzip

def check(path):
    with (gzip.open(path,'rt') if str(path).endswith('.gz') else open(path)) as f:
        r=int(f.readline())
        A={};B={};edges=[]
        perms=list(permutations(range(4)))
        v=(-7,2,2,3)
        for line in f:
            i,j,k,g=map(int,line.split())
            assert 0<=g<24
            p=perms[g]
            x=(i,j,k);y=tuple(t+v[h] for t,h in zip(x,p[1:]))
            assert min(x)>=0 and min(y)>=2 and sum(y)<=r+7
            a=p.index((p[0]+2)%4)-1
            b=2*p.index(1)+sum(i>j for i,j in combinations(p,2))%2
            assert a not in A.setdefault(x,{})
            assert b not in B.setdefault(y,{})
            A[x][a]=g
            B[y][b]=g
            edges.append((x,g))
    assert A.keys().isdisjoint(B.keys())
    assert all(len(row)==8 for row in B.values())
    cnt=0
    for i in range(r+1):
        for j in range(r-i+1):
            for k in range(r-i-j+1):
                x=(i,j,k)
                if x in B:continue
                assert len(A[x])==3
                cnt+=1
    nb=sum(sum(y)<=r for y in B)
    print(path,'radius',r,'inner sites',cnt+nb,'inner A',cnt,'inner B',nb,'other A',len(A)-cnt,'other B',len(B)-nb,'arcs',len(edges),'max source distance',max(sum(x) for x in A))
    return A,B,r,edges
if __name__=='__main__':
    if not __debug__:raise RuntimeError('verification requires assertions')
    for f in sys.argv[1:] or ['apex/r38.txt']:check(f)
