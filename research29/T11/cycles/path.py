from model import *
from math import gcd
from random import Random
def loops(t,seed=-1):
    part=set(t.parts[0]); r=Random(seed)
    root=t.parts[0][0] if seed==-1 else r.choice(t.parts[0])
    G={p:{q:d for q,d in t.nxt[p].items() if q in part} for p in part}
    R={p:{} for p in part}
    for a,E in G.items():
        for b,d in E.items():R[b][a]=d
    def reach(g):
        T={root:(0,0,0,0)}
        Q=[root]
        for p in Q:
            E=sorted(g[p].items())
            if seed>=0:r.shuffle(E)
            for b,d in E:
                if b not in T:T[b]=add(T[p],d);Q.append(b)
        assert set(T)==part
        return T
    left=reach(G);right=reach(R)
    out={add(left[p],right[p]) for p in part}
    for a,E in G.items():
        for b,d in E.items():out.add(add(left[a],add(d,right[b])))
    out.discard((0,0,0,0))
    return {v[:3] for v in out}
def testcone(V):
    index=0
    for a,b,c in combinations(sorted(V),3):
        index=gcd(index,det(a,b,c))
        if index==33:break
    if not index:return 0,False
    for a,b in combinations(sorted(V),2):
        pos=neg=False
        for x in V:
            d=det(a,b,x)
            if d>0:pos=True
            if d<0:neg=True
            if pos and neg:break
        if pos!=neg:return index,False
    return index,True
if __name__=='__main__':
    for c in ['1112','1123','2223']:
        t=Pattern(c)
        print(c,t.test())
        V=set()
        for i in range(-1,61):
            V|=loops(t,i)
            if i not in (-1,0,1,2,4,8,16,32,60):continue
            print(i,len(V),testcone(V))
            if testcone(V)[1]:break
