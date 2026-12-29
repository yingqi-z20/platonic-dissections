from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from more import *
from collections import Counter,defaultdict
def apply(g,x):
    return tuple((1 if s>0 else -1)*x[abs(s)-1]for s in G[g])
def typ(A,B,C):
    D=left(I[B[0]],B)
    H=closure(D+left(I[B[0]],right(right(C,I[C[0]]),B[0])))
    return H,D
def combine(H,D):
    return sorted(set(right(D,g)for g in H))
def pars():
    return Counter(typ(*s)for s in div643(-1))
def wall(u):
    return tuple(u[0]+a*u[1]+b*u[2]for a,b in product((-1,1),repeat=2))
K=[h for h in range(48)if ev(h,1)==1]
def act4(h):
    s=(30,6,2)
    a=wall(s)
    z=wall(apply(h,s))
    assert set(map(abs,z))==set(a)
    return tuple((a.index(abs(v)),v>0)for v in z)
J=[act4(i)for i in range(48)]
def masks(x,y):
    S=T=0
    for h,H in enumerate(J):
        if all(x[i]>=(x if d else y)[k]for i,(k,d)in enumerate(H)):S|=1<<h
        if all(y[i]>=(y if d else x)[k]for i,(k,d)in enumerate(H)):T|=1<<h
    return S,T
def interleave(z):
    if not z:
        yield ()
        return
    r,s=z[0],z[1:]
    for v in interleave(s):
        for k in range(len(v)+1):yield v[:k]+((r,),)+v[k:]
        for k in range(len(v)):yield v[:k]+(v[k]+(r,),)+v[k+1:]
def sequences():
    for a,b in product(range(1,5),repeat=2):
        if a==3:pass
def order(p=0,q=0):
    if p==4 and q==4:
        yield ()
        return
    for i,j in product(range(5-p),range(5-q)):
        if not i and not j:continue
        for T in order(p+i,q+j):yield ((i,j),)+T
def basic(W):return (W[0]==W[1])==(W[2]==W[3])
def test(X):
    V=set(X);V.discard((0,0))
    if not V:return True
    for a,b in V:
        L={int(a*d>b*c)-int(a*d<b*c)for c,d in V}
        if len(L)==1:
            return any(a*c+b*d<0 for c,d in V)
        if len(L)==2:return False
    return True
def parts():
    for T in order():
        x=sum(((k,)*i for k,(i,j)in enumerate(T)),())
        y=sum(((k,)*j for k,(i,j)in enumerate(T)),())
        if not (basic(x) and basic(y)):continue
        def row(x,k):return (x[0]>=k)+(x[-1]>=k)-(x[1]>=k)-(x[2]>=k)
        if not test([(row(x,k),row(y,k))for k in range(1,len(T))]):continue
        yield x,y
def orient(x,y):
    return sorted({tuple(y[i] for i,d in J[h])for h in K})
if __name__=='__main__':
    P=pars()
    L={t:tuple(bits(a)for a in combine(*t))for t in P}
    print('Types',len(P),Counter(len(h)for h,d in P))
    Q=Counter();R=Counter();T=Counter()
    for x,y in parts():
      for w in orient(x,y):
        S,F=masks(x,w)
        dim=max(x+w)+1-(1 if len(set(x))>=3 else 0)-(1 if len(set(w))>=3 else 0)
        Q[dim]+=1
        passed=[u for u,m in L.items()if all(S&v and F&v for v in m)]
        if passed:
            R[dim]+=1;T[dim]+=len(passed)
            if dim>=5 and R[dim]<4:print(x,w,S.bit_count(),F.bit_count(),[(len(h),d)for h,d in passed])
    print('Total',Q,'pass',R,T)
def directions(x,w):
    n=max(x+w)+1
    def row(x,k):return (x[0]>=k)+(x[3]>=k)-(x[1]>=k)-(x[2]>=k)
    A=[(row(x,k),row(w,k))for k in range(1,n)]
    def emit(T):
        def vec(Y):
            a,b,c,d=[sum(v for i,v in T if i<j)for j in Y]
            assert a+d==b+c
            return (a+d,c-a,b-a)
        return vec(x),zero,scale(vec(w),-1)
    def det(a,b):return a[0]*b[1]-a[1]*b[0]
    for i,a in enumerate(A):
        if not any(a):yield emit([(i,1)])
        for j,b in enumerate(A[:i]):
            if any(a) and lin(a,b)==(0,0):yield emit([(i,1),(j,1)])
            for k,c in enumerate(A[:j]):
                f=(det(b,c),det(c,a),det(a,b))
                if min(f)>0 or max(f)<0:
                    yield emit(list(zip((i,j,k),map(abs,f))))
def generate():
    P=defaultdict(list)
    for z in div643(-1):P[typ(*z)].append(z)
    L={t:tuple(bits(a)for a in combine(*t))for t in P}
    for x,y in parts():
      for w in orient(x,y):
        if min(tuple(w[i] for i,d in J[h])for h in K if tuple(x[i]for i,d in J[h])==x)!=w:continue
        S,F=masks(x,w)
        passed=[u for u,m in L.items()if all(S&v and F&v for v in m)]
        if not passed:continue
        R=tuple(directions(x,w))
        if not all(any(r[0][0]>0 for r in R)or not any(x)for _ in [0]):raise RuntimeError((x,w))
        Q=R+(((1,0,0),zero,(-1,0,0)),)
        if any(x) and any(w):rhs=[Q,R]
        else:rhs=[Q]
        yield x,w,[z for v in passed for z in P[v]],rhs
