"""Independent check of finite patches and parallel ray outlets."""
from collections import Counter, defaultdict
from itertools import permutations,combinations
from pathlib import Path
from math import gcd
import json,sys
G=list(permutations(range(4)))
D=[tuple((-7,2,2,3)[i] for i in g) for g in G]
a=[g.index(g[0]^2)-1 for g in G]
b=[3+2*g.index(1)+(sum(g[i]>g[j] for i,j in combinations(range(4),2))%2) for g in G]
R=(11,0,0,-11)
def plus(x,y):return tuple(i+j for i,j in zip(x,y))
def minus(x,y):return tuple(i-j for i,j in zip(x,y))
def phase(x):return sum(i*j for i,j in enumerate(x))%11
def orbit(p):
    (i,j,k,l),h=p
    assert i+j+k+l==0
    return p[0][axis]%11,*(p[0][j] for j in range(4) if R[j]==0),h
old=[9,11,15,17,21,23,8,10,14,16,20,22,6,7,12,13,18,19,0,1,2,3,4,5]
def end(c,g):return (c+phase(D[g]))%11,b[g]
table={(k//3+3,a[g]):g for k,g in enumerate(old)}
before={end(c,g): (c,h) for (c,h),g in table.items()}
assert len(table)==len(before)==24 and all(c<3 for c,h in before)
def classify():
    # Nodes are slots of the old A-cells, identified with their old B matches.
    E={p:{} for p in table}
    for p in E:
        c,h=p
        for g in range(24):
            if a[g]==h and end(c,g) in before:
                q=before[end(c,g)]
                assert q not in E[p]
                E[p][q]=minus(D[g],D[table[q]])
    reach={p:set(E[p]) for p in E}
    for p in E:
        for q in E:
            if p in reach[q]:reach[q].update(reach[p])
    classes={tuple(sorted(q for q in E if p in reach[q] and q in reach[p])) for p in E}
    classes=sorted(classes,key=lambda t:(-len(t),t))
    assert [len(t) for t in classes]==[11,11,1,1]
    classes[0],classes[1]=classes[1],classes[0]
    return E,classes
E,S=classify()
def det(x,y,z):
    return sum(x[i]*(y[(i+1)%3]*z[(i+2)%3]-y[(i+2)%3]*z[(i+1)%3]) for i in range(3))
def spanning(s):
    vectors=set()
    def go(root,u,path,d):
        for v,x in E[u].items():
            if v not in s or v<root or v==u:continue
            q=plus(d,x)
            assert v[0]==(root[0]+phase(q))%11
            if v==root:vectors.add(q)
            elif v not in path:go(root,v,path|{v},q)
    for p in s:go(p,p,{p},(0,0,0,0))
    index=gcd(*(det(x,y,z) for x,y,z in combinations(vectors,3)))
    assert index==11
    # No supporting plane through the origin can be spanned by two generators.
    for x,y in combinations(vectors,2):
        vals=[det(x,y,z) for z in vectors]
        assert not any(vals) or min(vals)<0<max(vals)
    print('class',s[0],'nodes',len(s),'different cycle vectors',len(vectors),'index',index,'full cone')
def parse(row,e,check=False):
    assert len(row)==5 and all(type(i)==int for i in row)
    x=tuple(row[:4]);g=row[4];assert 0<=g<24 and sum(x)==0
    if check:assert table[(e+phase(x))%11,a[g]]==g
    return (x,a[g]),(plus(x,D[g]),b[g])
def verify(path,v):
    global R,axis
    axis=3-v
    R=tuple(11*((i==axis)-(i==v)) for i in range(4))
    h=json.loads(Path(path).read_text())
    assert tuple(h['r'])==R
    e=h['e']
    taken=set();need=set();new=set()
    def occupy(d,p):
        assert p not in d,p
        d.add(p)
    for arc in h['old']:
        for p in parse(arc,e,True):occupy(taken,p)
    need=taken.copy()
    for k,name in enumerate(['D','P']):
        for row in h[name]:
            x=tuple(row);assert len(x)==4 and sum(x)==0 and int((e+phase(x))%11<3)==k
            for i in range(11):
                if (i>=3)==k:need.remove((x,i))
                else:occupy(need,(x,i))
    for arc in h['new']:
        for p in parse(arc,e):occupy(new,p)
    tails={};balance=[0,0]
    for direction,part,remove,insert in h['rays']:
        assert direction in (0,1) and part in (0,1) and len(remove)==len(insert)>0
        z=direction
        loss=[parse(t,e,True) for t in remove]
        gain=[parse(t,e) for t in insert]
        start=gain[0][z]
        occupy(new,start)
        assert loss[-1][z]==(plus(start[0],R),start[1])
        for j,(l,g) in enumerate(zip(loss,gain)):
            assert l[1-z]==g[1-z]
            assert j==0 or g[z]==loss[j-1][z]
            x,i=l[0];assert ((e+phase(x))%11,i) in S[part]
            for p in l:
                key=orbit(p)
                assert key not in tails
                tails[key]=p[0][axis]
        balance[part]+=1-2*z
    assert new==need,(len(new-need),len(need-new))
    for p in taken|new:
        key=orbit(p)
        assert key not in tails or p[0][axis]<tails[key]
    assert sum(balance)==11*(len(h['P'])-len(h['D']))
    print(path,'D',len(h['D']),'P',len(h['P']),'finite',len(h['old']),len(h['new']),'rays',len(h['rays']),'period slots',len(tails)//2,'balance',*balance)
    return tuple(balance)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    for s in S[:2]:spanning(s)
    for v in range(4):
        args=[Path(sys.argv[1] if len(sys.argv)>1 else 'pipes')/('p%d%s%d.json'%(v,name,k)) for name in ('add','sub') for k in (5,6)]
        assert {verify(f,v) for f in args}=={(5,6),(6,5),(-5,-6),(-6,-5)}
