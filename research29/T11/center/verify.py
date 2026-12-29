"""Exact index checks for hull.md and square.md. No SAT solver."""
from itertools import permutations, combinations, product
from collections import Counter
G=tuple(permutations(range(4)))
def inv(t):
    return sum(a>b for a,b in combinations(t,2))%2
def slot(t):
    i,k,p,l=t
    return frozenset((frozenset((i,k)),frozenset((p,l))))
def E(i):
    return tuple(int(j==i) for j in range(4))
def shift(i,j):
    return tuple(x-y for x,y in zip(E(i),E(j)))
def options(l,odd):
    return {t for t in G if t[-1]==l and inv(t)==odd}
def flip(t):
    return t[:2]+(t[3],t[2])
def hull(a,b,c):
    rows=[]
    for i,j in ((a,b),(b,a)):
        for t,u in (((c,i,0,j),(0,c,i,j)),((i,c,0,j),(c,0,i,j))):
            assert t[-1]==u[-1]==j and inv(t)==inv(u)
            assert {t,u}=={v for v in options(j,inv(t)) if v[2] in (0,i)}
            rows.append((t,u))
    assert {flip(t) for t,u in rows}=={v for v in G if v[3]==0 and v[2] in (a,b)}
    for r in range(2):
        assert slot(rows[r][1])==slot(rows[r+2][1])
        assert rows[r][1][0]==rows[r+2][1][0]
    for i,j in ((a,b),(b,a)):
        assert {v for v in G if v[2]==0 and v[3]==i}=={flip(v) for v in G if v[3]==0 and v[2]==i}
    ok=[]
    for z in product((0,1),repeat=4):
        if any(z[r]+z[r+2]>1 for r in range(2)):continue
        if len({inv(flip(t)) for (t,u),h in zip(rows,z) if h})!=2:continue
        ok.append(z)
    assert ok==[(0,0,1,1),(1,1,0,0)]
for a,b,c in permutations((1,2,3)):hull(a,b,c)
print('hull: all six relabelings verified, two choices each')
for a,b in ((2,3),(3,2)):
    d=(a,1,0,b);e=(a,1,b,0)
    assert options(b,inv(d))=={d,(0,a,1,b),(1,0,a,b)}
    assert options(0,inv(e))=={e,(b,a,1,0),(1,b,a,0)}
    assert slot(d)==slot(e) and e==flip(d)
    assert shift(b,0)==tuple(x-y for x,y in zip(E(e[2]),E(d[2])))
U=list(product((0,1),repeat=2))
Y=sorted({p for i,j in U for p in [(i+1,j),(i,j+1)]})
n=0
for z in product((0,1),repeat=len(Y)):
    B=dict(zip(Y,z))
    if not all(B[i+1,j] or B[i,j+1] for i,j in U):continue
    n+=1
    assert any((B[1,i] and B[2,i]) or (B[i,1] and B[i,2]) for i in (0,1))
print('square:',len(Y),'sites,',n,'assignments satisfying (1), none consistent')
