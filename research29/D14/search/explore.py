import math,sys,json,zlib,itertools
from collections import Counter
from pathlib import Path
from subprocess import Popen,PIPE
from itertools import product,combinations
from functools import lru_cache
from time import monotonic
path=Path(__file__).resolve().parent
P=[tuple(map(tuple,s))for s,h in json.loads(zlib.decompress((path.parents[2]/'golden/fourteen/seven.z').read_bytes()))[0]]
alpha=math.sqrt(5)
tau=alpha+1
rho=alpha+2
def text(V):return ' '.join(str(i)for p in V for i in p)
class Solver:
    def __init__(self):
        self.p=Popen([str(path/'batch14')],text=True,stdin=PIPE,stdout=PIPE)
        print(len(P),file=self.p.stdin)
        print(text([v for s in P for v in s]),file=self.p.stdin)
        self.nodes=0
    def solve(self,V,budget=2000,mode=0):
        if not V:return []
        V=sorted(V)
        assert 0<len(V)<=512 and not len(V)%7
        assert all(-3<=min(t)<=max(t)<27 for t in zip(*V))
        print(len(V),budget,mode,text(V),file=self.p.stdin,flush=True)
        n,s,*spec=self.p.stdout.readline().split()
        self.nodes+=int(n)
        if s=='Y':
            cover=[]
            for idx,m in zip(spec[::2],spec[1::2]):
                a=P[int(idx)]
                b=[x-y for x,y in zip(V[int(m)],a[0])]
                cover.append([int(idx),*b])
            assert len(cover)*7==len(V)
            return cover
        return False if s=='N' else None
    def close(self):
        self.p.stdin.close()
        assert self.p.wait()==0
    def __enter__(self):return self
    def __exit__(self,*exc):self.close()

Z0=[(0,0,0),(0,0,1),(0,1,0),(0,1,1),(1,0,0),(1,0,1)]
Z=[frozenset(Z0[:t])for t in range(7)]
Z[1]=frozenset({(0,0,1)})
Z[3]=frozenset({(0,0,0),(0,0,1),(1,0,1)})

def cases(lo,hi,wide=alpha-1):
    V=list(product(range(int((hi+wide)/alpha)+1),range(int((hi+wide)/alpha)+1),range(2)))
    levels=sorted({alpha*i+j+t for i,j,t in V if lo<alpha*i+j+t<hi+wide}|{lo,hi,hi+wide})
    intervals=list(zip(levels,levels[1:]))
    seen={}
    for i,(l,r) in enumerate(intervals):
        for j,(a,b) in enumerate(intervals):
            if min(a,l)>=hi or a-r>=wide-1e-7 or l-b>=wide-1e-7:continue
            S=frozenset((x,y,t) for x,y,t in V if alpha*x+y+t<=l+1e-8 and x+alpha*y+t<=a+1e-8)
            if S not in seen:seen[S]=(l,r,a,b)
    return seen
def test(lo=11,hi=18,budget=700,wide=3):
 t=monotonic()
 V=cases(lo,hi,wide*(alpha-1))
 print('cases',len(V),min(map(len,V)),max(map(len,V)),flush=True)
 bad=[]
 with Solver()as sl:
    for i,(S,k) in enumerate(V.items()):
        q=len(S)%7
        if not Z[q]<=S:ans=False
        else:ans=sl.solve(S-Z[q],budget)
        if ans is None or ans is False:
            bad.append((k,len(S),ans))
        if i%500==0:print(i,len(bad),sl.nodes,round(monotonic()-t,2),flush=True)
    print('result',len(bad),Counter((int(min(a,b)),flag)for (a,_,b,_),n,flag in bad),round(monotonic()-t,2),flush=True)
if __name__=='__main__':test(*map(int,sys.argv[1:]))
