from tree70 import *
from itertools import chain
D0=sorted(set(map(undir,D)),key=key)
DEFK=(3,4,7,8)
DEFJ=(0,1,8)
def packets(K=DEFK,J=DEFJ):
    seen=set()
    for m,n,v,H,tail in axes3(K,J):
        S=frozenset(v)
        if S in seen:continue
        seen.add(S)
        for h in F:
            B=[act(h,x)for x in m+n]
            if not all(undir(x) in D0[:4]for x in B):continue
            b=[tuple(t.a for t in x)for x in B]
            yield tuple(b[:3]),tuple(b[3:]),H,tail,h
def vertices(A,B):
    return ((0,0,0),*A,*(diff(u,v)for u,v in zip(A,B)))
def normalize(V):
    w=min(V)
    return tuple(sorted(diff(v,w)for v in V))
def signed_tables(K=DEFK,J=DEFJ):
    return {normalize(vertices(m,n)):(m,n)for m,n,H,T,h in packets(K,J)}
def box(V):
 return tuple(sorted(max(t)-min(t)for t in zip(*V)))
def go(K=DEFK,J=DEFJ):
 T=signed_tables(K,J);print('shapes',len(T))
 C=Counter(box(V)for V in T)
 print(C)
 A=[(1,1,1),(1,-1,-1),(-1,1,-1)]
 L={x:u for x in product(range(-4,5),repeat=3)for u in [tuple(sum(a*b for a,b in zip(t,x))for t in zip(*A))]}
 M={v:k for k,v in L.items()}
 B={normalize(tuple(M[v]for v in s)) for s in T}
 print(Counter(box(V)for V in B))
 print('axes',Counter(len(set(min(u,neg(u))for u in m+n))for m,n in T.values()))
 for V in list(B)[:4]:print(V)
if __name__=='__main__':
 go()
