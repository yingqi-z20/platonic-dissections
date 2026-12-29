from order import *
from math import gcd
def orders(n):
    if n==0:
        yield ()
        return
    for p in orders(n-1):
        for j in range(max(p,default=-1)+1):
            yield p+(j,)
        for j in range(max(p,default=-1)+2):
            yield tuple(t+(t>=j)for t in p)+(j,)
def support(A):
    def det(a,b):return a[0]*b[1]-a[1]*b[0]
    for i,a in enumerate(A):
        if not any(a):yield [(i,1)]
        for j,b in enumerate(A[:i]):
            if any(a)and lin(a,b)==(0,0):yield [(i,1),(j,1)]
            for k,c in enumerate(A[:j]):
                f=(det(b,c),det(c,a),det(a,b))
                if min(f)>0 or max(f)<0:
                    yield list(zip((i,j,k),map(abs,f)))
def convert(X,T):
    P=[sum(v for i,v in T if i<j)for j in X]
    x,y,z=[a+b for a,b in zip(P[::2],P[1::2])]
    c=2*(P[1]-P[0])
    assert c>=0 and all(2*(b-a)==c for a,b in zip(P[::2],P[1::2]))
    r=((x+y,y-x,c),zero,(y-z,y+z,c))
    g=gcd(*sum(r,()))
    return tuple(tuple(t//g for t in v)for v in r)
def directions(X):
    n=max(X)
    A=[]
    for j in range(n):
        a,b,c=[int(x<=j<y)for x,y in zip(X[::2],X[1::2])]
        A.append((a-b,b-c))
    Z=list(support(A))
    if set(range(n))!={i for T in Z for i,v in T}:return
    Q=tuple(convert(X,T)for T in Z)
    for R in [Q,Q+(((1,0,0),zero,(0,1,0)),)]:
        if R and all(any(r[i]!=r[j]for r in R)for i,j in combinations(range(3),2)):
            yield R
def inside(z):return z[0]+abs(z[1])+abs(z[2])<=0
def swap(z):return z[1],z[0],z[2]
def test0(t):
    v,_,w=t
    return bits(g for g in range(48)if all(inside(lin(apply(g,r),v,-1))for r in (v,w)))
def test2(t):
    v,_,w=t
    return bits(g for g in range(48)if all(inside(swap(lin(apply(g,r),w,-1)))for r in (v,w)))
def generate_adj():
    Q=defaultdict(list)
    for s in div643(2):Q[typ(*s)].append(s)
    L={t:tuple(bits(a)for a in combine(*t))for t in Q}
    for X in orders(6):
        if not (all(a<=b for a,b in zip(X[::2],X[1::2]))):continue
        for R in directions(X):
            V=[tuple(sum(v)for v in zip(*(r[j]for r in R)))for j in range(3)]
            S=test0(V)
            F=test2(V)
            for k in (test0,test2):
                assert k(V)==bits(h for h in range(48)if all(k(r)>>h&1 for r in R))
            W=[s for u,m in L.items()if all(S&b and F&b for b in m) for s in Q[u]]
            if W:yield X,W,R
if __name__=='__main__':
    C=Counter();T=Counter()
    for k,(X,W,R) in enumerate(generate_adj()):
        job('a'+str(k),W,[R],2)
        C[len(R)]+=1;T[len(R)]+=len(W)
    print(C,T,file=sys.stderr)
