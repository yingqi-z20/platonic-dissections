"""Check forced sites with formal coefficient pairs, in units of s and lambda."""
from itertools import permutations, combinations
idx=range(4)
G=list(permutations(idx))
def vec(s=0,t=0):return ((s,t),)*4
def e(i,s,t):return tuple((s,t) if j==i else (0,0) for j in idx)
def add(*args):return tuple(tuple(map(sum,zip(*a))) for a in zip(*args))
def neg(v):return tuple((-a,-b) for a,b in v)
def moves(g):
    m=[None]*4
    for i,v in zip(g,(0,2,3,1)):m[i]=v
    delta=tuple(((-3,-1),(1,0),(1,0),(1,1))[i] for i in m)
    return delta,m.index(m[0]^2),m.index(1),sum(a>b for a,b in combinations(m,2))%2
def choices(x,i,k):
    hits=[]
    for g in G:
        d,a,l,r=moves(g)
        if g[0]==i and g[1]==k:hits.append((add(x,d),l,r))
    assert len(hits)==2
    return hits
P=lambda j,i:add(e(i,4,2),e(j,-4,0))
Q=lambda j,i:add(e(i,4,1),e(j,-4,1))
Z=lambda j,i:add(e(i,0,1),e(j,0,1))
Y=lambda j,i,k:add(vec(1),e(j,-4,0),e(i,0,1),e(k,0,1))
def main():
    assert len({x for j in (2,3) for i in idx if i!=j for x in (P(j,i),Q(j,i))})==12
    blocked={}
    for j in idx:
        forced=set()
        for i,k in combinations([s for s in idx if s!=j],2):
            l=6-i-j-k
            y=Y(j,i,k)
            opts=[]
            for h in (i,k):
                z,=[q for q in choices(P(j,h),h,l) if q[0]!=y]
                opts.append(z)
            assert len(set(opts))==2 and set(opts)==set(choices(Q(j,l),l,j))
            incoming=[]
            for g in G:
                d,a,b,r=moves(g)
                if b!=l or d[j]==(1,1):continue
                x=add(y,neg(d))
                incoming.append((x,a))
            assert len(incoming)==4
            for h in (i,k):
                a=next(g for g in G if g[0]==j and g[1]==h)
                assert all((z,moves(a)[1]) in incoming for z in (P(j,h),Z(j,h)))
            forced.update(incoming)
        assert len(forced)==6
        blocked[j]=forced
    for i,j in combinations(idx,2):
        (u,a),=blocked[i]&blocked[j]
        assert u==Z(i,j) and {a,0} in ({i,j},set(idx)-{i,j})
    print('12 A sites, 4 possible low indices, 12 forced B sites, 6 shared-slot contradictions verified')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    main()
