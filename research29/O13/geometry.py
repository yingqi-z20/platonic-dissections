"""Generate subgroups, orientation tables and ray descriptions."""
import sys
from itertools import permutations,combinations,product
from functools import lru_cache

G=[tuple(-x if j>>b&1 else x for b,x in enumerate(p))
   for p in permutations((1,2,3)) for j in range(8)]
def ev(g,s):return G[g][s-1] if s>0 else -G[g][-1-s]
P=[[G.index(tuple(ev(g,s) for s in h)) for h in G] for g in range(48)]
I=[r.index(0) for r in P]
def bits(q):return sum(1<<x for x in q)
def left(g,S):return tuple(sorted(P[g][x] for x in S))
def right(S,g):return tuple(sorted(P[x][g] for x in S))
def closure(U):
    S={0}
    todo=[0]
    while todo:
        x=todo.pop()
        for u in U:
            y=P[x][u]
            if y not in S:
                todo.append(y)
                S.add(y)
    return tuple(sorted(S))
@lru_cache(None)
def groups():
    result={(0,)}
    todo=[(0,)]
    while todo:
        H=todo.pop()
        for g in range(1,48):
            if g in H:continue
            K=closure(H+(g,))
            if K not in result:
                result.add(K)
                todo.append(K)
    return sorted(result)
@lru_cache(None)
def cosets(n):
    return sorted({right(H,g) for H in groups() if len(H)==n for g in range(48)})
def parity(S):
    k=0
    for x in S:k^=1<<(x//8)
    return k
def tables(n):
    a,b,c=n
    for A in groups():
        if len(A)!=a:continue
        for B in cosets(b):
            if min(left(g,B) for g in A)!=B:continue
            stab=[g for g in A if left(g,B)==B]
            p=parity(A+B)
            for C in cosets(c):
                if (p^parity(C)).bit_count()!=3:continue
                if any(left(g,C)<C for g in stab):continue
                yield A,B,C

def ordinary(ac):
    for A,B,C in tables((8,3,2)):
        R={ev(g,1) for g in A}
        T={ev(g,ac) for g in C}
        if len(R)==4 and len(T)==2 and not R&T:
            yield A,B,C

zero=(0,0,0)
def faces(V):
    for i in range(1,1<<len(V)):
        yield tuple(x for j,x in enumerate(V) if i>>j&1)
def lin(v,w,m=1):return tuple(a+m*b for a,b in zip(v,w))
def scale(v,m):return tuple(m*a for a in v)
def opposite():
    def rays(s,x,y,edge):
        return (s,0,0), (s*(abs(x)+abs(y)),x,y)
    def types(s,pairs):
        return sorted({T for x,y in pairs for T in faces(rays(s,x,y,None))})
    for v in types(1,[(1,0),(1,1)]):
        for w in types(-1,[(a,b) for a,b in product([-1,0,1],repeat=2) if a or b]):
            yield tuple((x,zero,zero) for x in v)+tuple((zero,zero,x) for x in w)
def adjacent():
    # D=a-b,S=a+b,T=2m-a-b. For c=0 these are nonnegative.
    for R in faces((((1,-1,0),zero,(1,-1,0)),((1,1,0),zero,(0,2,0)),(zero,zero,(-1,1,0)))):
        if all(any(any(t[j]) for t in R) for j in (0,2)) and any(t[0]!=t[2] for t in R):
            yield R
    # c=1, b=j, a=m+k. Free direction increases m.
    for j,k in product(range(-1,2),repeat=2):
        m=max(abs(j)+1-k,abs(k)+1-j)
        base=((m+k,j,1),zero,(k,m+j,1))
        free=((1,0,0),zero,(0,1,0))
        yield (base,)
        yield (base,free)
def line(m,breaks=((0,1),(1,2),(1,1))):
    def t(p,q):
        w=[zero,(q,q,0)]
        w.insert(m,(p,p,0))
        return tuple(w)
    for lo,hi in zip(breaks,breaks[1:]):
        yield (t(*lo),t(*hi))
        if hi[0]!=hi[1]:yield (t(*hi),)

def job(id,tables,rays,s=0):
    A=list(tables);T=list(rays)
    print(id,s,len(A),len(T))
    for a,b,c in A:print(bits(a),bits(b),bits(c))
    for r in T:print(len(r),*(x for t in r for w in t for x in w))

def main(args):
    for name in args:
        if name=='opp':job(name,ordinary(-1),opposite(),-1)
        elif name=='adj':job(name,ordinary(2),adjacent(),2)
        else:
            if ',' in name:n=tuple(map(int,name.split(',')))
            else:n=tuple(map(int,name))
            V=list(tables(n))
            for m in range(3):
                if m and n[m]==n[m-1]:continue
                job(name+'_'+str(m),V,line(m))
if __name__=='__main__':main(sys.argv[1:])
