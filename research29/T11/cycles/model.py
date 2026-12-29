from itertools import permutations, combinations
from collections import defaultdict,Counter
from pathlib import Path
G=list(permutations(range(4)))
A=[g.index(g[0]^2)-1 for g in G]
B=[2*g.index(1)+sum(a>b for a,b in combinations(g,2))%2 for g in G]
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def det(a,b,c):
    return sum(a[i]*(b[i-2]*c[i-1]-b[i-1]*c[i-2]) for i in range(3))
class Pattern:
    def __init__(self,code):
        data=(Path(__file__).resolve().parent/'cert'/('choice'+str(code))).read_text().splitlines()
        self.code=code
        s,z,self.p,a,b,f,m,da,db=map(int,data[0].split())
        self.s=s;self.C={i for i in range(self.p) if f>>i&1}
        self.w=(0,1,a,b);v=(-2*s-z,s,s,z)
        self.D=[tuple(v[i] for i in g) for g in G]
        self.dc=[self.phase(d) for d in self.D]
        self.chosen=[set() for _ in range(self.p)]
        for l in data[1:]:
            c,*e=map(int,l.split())
            assert c not in self.C and all(0<=h<24 for h in e) and len(e)==3
            assert not self.chosen[c]
            self.chosen[c]=set(e)
    def phase(self,d):return sum(a*b for a,b in zip(d,self.w))%self.p
    def test(self,strict=True,expected=(0,0,0,0)):
        src={};dst={};counts=Counter();v=(0,)*4
        for i,h in enumerate(self.chosen):
            for g in h:
                a=(i,A[g]);b=((i+self.dc[g])%self.p,B[g])
                assert a not in src and b not in dst
                src[a]=g;dst[b]=a;v=add(v,self.D[g]);counts[g]+=1
        assert set(src)=={(c,k) for c in range(self.p) if c not in self.C for k in range(3)}
        assert set(dst)=={(c,k) for c in self.C for k in range(8)}
        assert v==expected
        nxt={a:{} for a in src}
        for i,j in src:
            for g,k in enumerate(A):
                if k!=j or src[i,j]==g:continue
                b=((i+self.dc[g])%self.p,B[g])
                if b in dst:
                    t=dst[b]
                    nxt[i,j][t]=sub(self.D[g],self.D[src[t]])
        self.nxt=nxt;self.src=src;self.dst=dst
        if strict:
            assert min(map(len,nxt.values()))>=1
            assert len({k for row in nxt.values() for k in row})==len(src)
        closure={k:{k}|set(row) for k,row in nxt.items()}
        for x in closure:
            for k in closure:
                if x in closure[k]:closure[k]|=closure[x]
        classes=sorted({tuple(sorted(t for t in closure[k] if k in closure[t])) for k in closure},key=len,reverse=True)
        self.parts=classes
        return [len(s) for s in classes],sum(map(len,nxt.values()))+len(src)
