"""Integer-only verification of the exclusions for 2n up to 55."""
from itertools import permutations,product
from math import comb
from pathlib import Path
from collections import Counter

def count(n):return 0 if n<0 else comb(n+3,3)
def comp(n):
    for a in range(n+1):
        for b in range(n-a+1):
            for c in range(n-a-b+1):
                yield a,b,c,n-a-b-c
def capacity(w,s):
    # Count by multiplying four short polynomials, with each exponent < width.
    f=[1]
    for a in w:
        new=[0]*(len(f)+a-1)
        for j,x in enumerate(f):
            for k in range(a):new[j+k]+=x
        f=new
    return f[s] if 0<=s<len(f) else 0
def mark(t,w,x):
    return all(a<=b<a+r for a,b,r in zip(t,x,w))
def peak(Y,w,d):
    return max(sum(m for x,m in Y if mark(t,w,x)) for t in comp(d))
def read(h):
    res={}
    if h<44:return res
    for line in Path(__file__).with_name('cert').joinpath(str(h)+'.txt').read_text().splitlines():
        u,v,a,b,c,d,k,*tail=map(int,line.split())
        assert k>0 and len(tail)==5*k
        Y=[]
        for i in range(k):
            x=tuple(tail[5*i:5*i+4]);m=tail[5*i+4]
            assert min(x)>=0 and 0<h-2*sum(x)<8 and m>0
            Y.extend((p,m) for p in set(permutations(x)))
        key=u,v,(a,b,c,d)
        assert key not in res
        res[key]=Y
    return res

def candidates(h,r):
    p=(11+r)//2;m=11-p
    X={}
    for N in range(h//2,-1,-1):
        if not 0<h-2*N<8:continue
        M=h-4-N
        q,rem=divmod(24*(p*count(N)-m*count(M)),11*r)
        if rem or q<0:return
        X[N]=q
    for d in range(1,h//6+1):
        for c in range(d,h//2+1):
            for b in range(c,h//2-c-d+1):
                if 24*b*c*d<max(X.values()):continue
                for a in range(b,h-b-c-d+1):
                    w=a,b,c,d
                    for u in range(h-sum(w)+1):
                        v=h-sum(w)-u
                        if max(u,v)*2>=h:continue
                        if 2*(a+max(u,v))<h:continue
                        if any(24*capacity(w,N-u)<k for N,k in X.items()):continue
                        yield p,u,v,w,X
def possible(h,p,u,v,w,X,fields):
    # Orbit counts using the minimum translation cost of fitting into a box.
    for N,k in X.items():
        for t,c in ((u,24*count(N)-p*k),(v,p*k)):
            wrong=0
            for x,amt in fields[N]:
                if sum(max(0,j+1-l) for j,l in zip(x,w))>t:wrong+=24*amt
                if wrong>c:return False
    r=[u]*p+[v]*(11-p)
    V=[2*(w[0]+t)>=h for t in r]
    J=[sum(max(0,h-4*i) for i in w[:2])<=4*t for t in r]
    if sum(V)<4 or sum(J)<6:return False
    if 4*w[1]<h and sum(x or y for x,y in zip(V,J))<10:return False
    for m in (3,4):
        if sum(max(0,h-2*m*i) for i in w[:m])>2*m*max(u,v):return False
    return True

def check(h):
    tests=read(h)
    fields={i:list(Counter(tuple(sorted(x,reverse=True)) for x in comp(i)).items()) for i in range(h//2+1) if 0<h-2*i<8}
    counts=Counter()
    for r in range(1,11,2):
        for p,u,v,w,X in candidates(h,r):
            counts['boxes']+=1
            if not possible(h,p,u,v,w,X,fields):continue
            Y=tests.pop((u,v,w))
            left=p*peak(Y,w,u)+(11-p)*peak(Y,w,v)
            assert left<sum(m for _,m in Y)
            counts['weights']+=1
    assert not tests
    print('2n',h,'after capacity',counts['boxes'],'integer weights checked',counts['weights'],'all excluded',flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    for h in (11,22,33,44,55):check(h)
