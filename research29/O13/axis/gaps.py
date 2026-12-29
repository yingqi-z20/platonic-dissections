from itertools import combinations
from collections import Counter
def kinds(m):
 for v in range(1<<m):
    # each set bit is single, ends not single
    if not v or v&1 or v>>(m-1):continue
    s=v.bit_count()
    if m*2-s<=11:yield v
def equivalent(m,v):
 return int(f'{v:0{m}b}'[::-1],2)
if __name__=='__main__':
 for m in range(3,10):print(m,Counter(t.bit_count()for t in kinds(m)))
from math import gcd
from functools import lru_cache
def primitive(v):
 g=gcd(*v)
 if g==0:return v
 return tuple(x//g for x in v)
def add(a,b,s=1,t=1):return tuple(s*x+t*y for x,y in zip(a,b))
def intersect(U,f):
 V=[];P=[];N=[]
 for u in U:
    z=sum(a*b for a,b in zip(f,u))
    if not z:V.append(u)
    else:(P if z>0 else N).append((u,z))
 for x,y in P:
    for p,q in N:
        if not any(all((not c)or a or b for a,b,c in zip(x,p,u))for u in U if u!=x and u!=p):
            V.append(primitive(add(x,p,-q,y)))
 if any(not any(u[i] for u in V)for i in range(len(f))):return ()
 return tuple(sorted(V))
def key(U,i,j):
 return tuple(sum(u[i:j]) for u in U)
def dif(m,i,j,k,l):
 return tuple((i<=t<j)-(k<=t<l)for t in range(m-1))
def spaces(m,b):
 start=tuple(sorted(tuple(int(i==j)for i in range(m-1))for j in range(m-1)))
 seen=set();C=Counter()
 def rec(U):
    if not U or U in seen:return
    seen.add(U)
    best=None
    for mid in range(1,m-1):
        if not b>>mid&1:continue
        opts=[];ok=False
        for i in range(mid):
          for j in range(mid+1,m):
            if i==0 and j==m-1:continue
            d=add(key(U,i,mid),key(U,mid,j),1,-1)
            if not any(d):ok=True;break
            if min(d)<0<max(d):opts.append(dif(m,i,mid,mid,j))
          if ok:break
        if ok:continue
        if not opts:return
        if best is None or len(opts)<len(best):best=opts
    freq={}
    for i,j in combinations(range(m),2):
        h=key(U,i,j);freq.setdefault(h,[]).append((i,j))
    if best is None:
      for h,t in freq.items():
        if len(t)>1:continue
        i,j=t[0]
        if not ((b>>i|b>>j)&1):continue
        opts=[]
        for v,q in freq.items():
           if v==h:continue
           d=add(h,v,1,-1)
           if min(d)<0<max(d):opts.append(dif(m,i,j,*q[0]))
        if not opts:return
        if best is None or len(opts)<len(best):best=opts
    if best is None:
        yield U;return
    for a in best:yield from rec(intersect(U,a))
 yield from rec(start)
def allcases():
 for m in range(3,10):
  for b in kinds(m):
    if b>equivalent(m,b):continue
    yield m,b,list(spaces(m,b))
def print_cases(k=9):
 for m,b,L in allcases():
    for U in L:print(m,b,len(U),*sum(U,()),flush=True)
def read(path='gaps.in'):
 for s in open(path):
    m,b,n,*v=map(int,s.split())
    yield m,b,tuple(tuple(v[j*(m-1):(j+1)*(m-1)])for j in range(n))
