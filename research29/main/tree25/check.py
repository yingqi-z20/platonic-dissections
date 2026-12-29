"""Local tests and tetrahedron enumeration in the D25/I25 forest argument.
All directions are exact.  No SAT solver or heuristic pruning is used.
"""
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("run without -O")
sys.path.insert(0,str(Path(__file__).resolve().parents[3] / 'golden'))
from verify import D, I, dot, neg, p, one, plus, zero
from check_proper import G as rot, action, flat

V = sorted(D,key=flat)
E = tuple(range(20))
O = tuple(range(120))
d = V.index((one,one,one))
opposite = [V.index(neg(x)) for x in V]


def group():
    faces = [frozenset(u for u in I if dot(v,u) == p+one) for v in V]
    assert len(set(faces)) == 20 and all(len(f)==3 for f in faces)
    acts = [tuple(faces.index(frozenset(action(g,v) for v in f)) for f in faces)
            for g in rot]
    acts += [tuple(opposite[i] for i in g) for g in acts]
    assert len(set(acts)) == 120
    mul = [[acts.index(tuple(g[i] for i in h)) for h in acts] for g in acts]
    inv = [row.index(acts.index(E)) for row in mul]
    rays = [tuple(h for h in O if acts[h][d]==x) for x in E]
    assert all(len(r)==6 for r in rays)
    return acts,mul,inv,rays


acts,mul,inv,rays = group()
H = rays[d]
dots = [[dot(x,y) for y in V] for x in V]


def check_orbits():
    for i in E:
        for j in E:
            actual = {(g[i],g[j]) for g in acts}
            expected = {(a,b) for a,b in product(E,repeat=2) if dots[a][b]==dots[i][j]}
            assert actual==expected


def used(S):
    return {dots[i][j] for i,j in combinations(S,2)}


def minimal(U,group):
    return not any(tuple(sorted(acts[g][i] for i in U)) < U for g in group)


def check_stars():
    # Possible incoming directions of four leaves whose receiver set has size five.
    us = set(frozenset(used(t)) for t in combinations(E,5))
    T = [t for t in combinations(E,4) if any(not u & used(t) for u in us)]
    assert len(T)==10 and all(used(t)=={-one} for t in T)
    blocks = [(0,3,17,18),(1,10,12,15),(2,9,13,14),(4,6,8,19),(5,7,11,16)]
    assert set(T)==set(blocks)|{tuple(sorted(opposite[i] for i in b)) for b in blocks}
    assert set().union(*blocks)==set(E)
    for i,t in enumerate(blocks):
        assert tuple(map(sumZ,zip(*(V[a] for a in t))))==(zero,)*3
        for j,u in enumerate(blocks):
            assert len(set(t)&{opposite[z] for z in u})==int(i!=j)
    # 6 rational directions already occur in D: take the three axes by
    # differences in the cube, and phi times these axes by differences
    # in the other twelve vertices.
    diffs = {plus(x,neg(y)) for x,y in product(V,repeat=2)}
    for j in range(3):
        for t in (one,p):
            assert tuple(t+t if i==j else zero for i in range(3)) in diffs
    print("D: 10 tetrahedra, two opposite partitions and rank 6 checked.")


def sumZ(xs):
    return sum(xs,zero)


def norm(S):
    """Normalize under left translation, by moving any one element to identity."""
    return min(tuple(sorted(mul[inv[a]][b] for b in S)) for a in S)


def leaves(U,W,a,b):
    # U = Jd. W = directions from the leaves to this vertex.
    allowed = set(O)
    for w in W:
        covered = {g for g in O if acts[g][w] in U}
        if not covered <= allowed:
            return None
        allowed -= covered
    out = None
    mixed = []
    for i in E:
        left = allowed.intersection(rays[i])
        special = opposite[i] in U
        if len(left) != a+b*special:
            return None
        if special and b:
            mixed.append(left)
        elif out is None:
            out=norm(left)
        elif out!=norm(left):
            return None
    incoming = None
    for left in mixed:
        possible = {norm(left-set(M)) for M in combinations(left,a) if norm(M)==out}
        incoming = possible if incoming is None else incoming & possible
        if not incoming:
            return None
    return out,incoming


def end_pairs(a,b,out,incoming):
    """Normalize the two sets of arrow labels by simultaneous right translation."""
    assert out is not None and incoming
    for P in combinations(H,a):
        if norm([inv[h] for h in P])!=out:
            continue
        for Q in combinations(rays[opposite[d]],b):
            if norm([inv[h] for h in Q]) not in incoming:
                continue
            if not any((tuple(sorted(mul[h][t] for h in P)),
                        tuple(sorted(mul[h][t] for h in Q))) < (P,Q) for t in H):
                yield P,Q


def two_vertices(U,W,P,Q,r,S):
    # At the first vertex are incoming leaves and P outgoing, Q incoming.
    # At its neighbor Q is outgoing, P incoming, plus r outgoing and S incoming.
    @lru_cache(None)
    def mask(g,T):
        v = 0
        for h in T:
            v |= 1 << mul[g][inv[h]]
        return v

    full = (1 << 240)-1
    occupied = sum(1 << g for g in O if any(acts[g][w] in U for w in W))
    choices = []
    for u,first,second in ([(v,P,Q+(r,)) for v in E]+[(v,Q,P+S) for v in U]):
        options = []
        for g in rays[u]:
            m = mask(g,first) | (mask(g,second) << 120)
            if m.bit_count()==len(first)+len(second) and not m & occupied:
                options.append(m)
        if not options:
            return False
        choices.append(options)
    mask.cache_clear()

    def solve(groups,used):
        if not groups:
            return used==full
        best = None
        for j,v in enumerate(groups):
            live = [m for m in v if not m & used]
            if not live:
                return False
            if best is None or len(live)<len(best):
                best,index = live,j
        rest = groups[:index]+groups[index+1:]
        return any(solve(rest,used|m) for m in best)

    return solve(choices,occupied)


def check_ends():
    receiver = [U for U in combinations(E,5) if minimal(U,O)]
    assert len(receiver)==149
    for t,a,b in ((1,4,2),(2,2,4),(2,3,0),(3,1,2)):
        ws=[W for W in combinations(E,t) if opposite[d] not in W and minimal(W,H)]
        count=expanded=tests=0
        for U,W in product(receiver,ws):
            if used(U) & used(W):
                continue
            result=leaves(U,W,a,b)
            if result is None:
                continue
            count+=1
            assert (t,a,b)==(2,2,4)
            for P,Q in end_pairs(a,b,*result):
                expanded+=1
                for v in E:
                    if v==d:
                        continue
                    for r,S in product(rays[opposite[v]],combinations(rays[v],2)):
                        tests+=1
                        assert not two_vertices(U,W,P,Q,r,S)
        print((t,a,b),"U",len(receiver),"W",len(ws),"local",count,
              "end pairs",expanded,"extensions",tests,"survivors 0")
        assert (count,expanded,tests)==((2,4,6840) if t==2 and a==2 else (0,0,0))


def check_weights():
    passed=[]
    for a in range(1,13):
        b=25-a
        possible=[(s,t) for s in range(1+120//b) for t in range(1+120//a)
                  if b*s+a*t==120]
        if any(s>t for s,t in possible) and any(s<t for s,t in possible):
            passed.append(a)
    assert passed==[1,5,6,10]
    print("Small class sizes by orbit counts:",passed)


if __name__=="__main__":
    check_weights()
    check_orbits()
    check_stars()
    check_ends()
