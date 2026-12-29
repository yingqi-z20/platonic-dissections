import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'certificate'))
from geometry import *
from math import gcd
def magnitude(a):return sum(map(abs,a))
def act(h,x): return tuple((1 if g>0 else -1)*x[abs(g)-1] for g in G[I[h]])
def pair(u,v):return lin(u,v,-1)
def shifts(m,b,first=0,last=1,n=0):
 # m groups after fixing the first. Scale primitive in D3.
 Z=[p for p in product(range(-b,b+1),repeat=3)if 0<magnitude(p)<=b and sum(p)%2==0]
 Z.sort()
 ids={v:i for i,v in enumerate(Z)}
 R=[[ids[act(g,x)]for x in Z]for g in range(48)]
 N=[{i for i,y in enumerate(Z)if magnitude(pair(x,y))<=b and x!=y}for x in Z]
 def rec(L,good,stab):
    d=len(L)
    if d==m:
       V=[zero]+[Z[i]for i in L]
       if gcd(*sum(V,()),*(sum(x)//2 for x in V))>1:return
       if max(magnitude(pair(x,y))for x,y in combinations(V,2))<=n:return
       yield V;return
    for i in sorted(good):
        if any(g[i]<i for g in stab):continue
        if d>=last and i<=L[-1]:continue
        Q=good&N[i]
        if d>=last-1:Q={x for x in Q if x>i}
        yield from rec(L+[i],Q,[g for g in stab if g[i]==i])
 yield from rec([],set(range(len(Z))),R)
def A4():
 return tuple(h for h in range(48)if G[h][0]*G[h][1]*G[h][2]>0 and abs(G[h][0])%3+1==abs(G[h][1]))
def families(H,typ):
 C=closure((G.index((2,3,1)),))
 D=tuple(h for h in H if h<8 and G[h][0]*G[h][1]*G[h][2]>0)
 assert len(C)==3 and len(D)==4
 C3=sorted(set(right(C,g)for g in H))
 if typ=='4333':
    # Fix D and C under conjugations on output, take all right cosets of C and D. Right relabeling can fix D but also moves the shifts.
    for V in product(sorted(set(right(D,g)for g in H)),*([C3]*3)):yield V
def write(H,tables,points,f):
 T=list(tables);V=list(points)
 print(len(T[0]),len(T),len(V),bits(H),file=f)
 for S in T:print(*map(bits,S),file=f)
 for L in V:print(*sum(L,()),file=f)
if __name__=='__main__':
 H=A4()
 typ=sys.argv[1]
 write(H,families(H,typ),shifts(len(typ)-1,int(sys.argv[2]),n=int(sys.argv[3])if len(sys.argv)>3 else 0),sys.stdout)
