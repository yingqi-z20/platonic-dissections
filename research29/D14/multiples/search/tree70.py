from masks import *
d=(zero,q,p);Y=orbit(d)
I0=sorted(I,key=key)
P=[[I0.index(act(g,u))for u in I0]for g in F]
ALL=(1<<12)-1
def masks(U,P=P):
 return tuple(sum(1<<g[i]for i in U)for g in P)
def search():
 Klist=[]
 for K in combinations(range(12),4):
   k=masks(K)
   if k[0]!=min(k[g]for g in Y[d]):continue
   L=[(i,j,l)for i,j,l in combinations(Y[d],3)if k[i]|k[j]|k[l]==ALL]
   if L:Klist.append((K,L))
 print('K',len(Klist))
 count=Counter()
 for K,L in Klist:
    k=masks(K)
    for J in combinations(range(12),3):
        j=masks(J)
        for i,r,t in L:
           T=j[i]|j[r]|j[t]
           if T.bit_count()!=9:continue
           for h in range(120):
              if j[h]|T==ALL:
                  count[K,J]+=1
 print('count',len(count),count.most_common(10))
if __name__=='__main__':search()
def examine(K,J):
 k,j=masks(K),masks(J)
 W=[]
 for u,R in Y.items():
    for i,r,t in combinations(R,3):
        if k[i]|k[r]|k[t]!=ALL:continue
        T=j[i]|j[r]|j[t]
        if T.bit_count()!=9:continue
        if j[0]|T==ALL:
           W.append((u,[i,r,t]))
 C=[]
 for g,h in combinations(range(1,120),2):
    if k[g]|k[h]|k[0]!=ALL:continue
    if len({d,act(F[g],d),act(F[h],d)})!=3:continue
    C.append((0,g,h))
 return W,C
def value(v):return tuple(t.a+t.b*1.618 for t in v)
def detail(K,J):
 W,C=examine(K,J)
 print('W',len(W),[(value(t),dot(t,d),u)for t,u in W])
 print('C',len(C),Counter(tuple(sorted(round(dot(act(F[i],d),act(F[j],d)).a+dot(act(F[i],d),act(F[j],d)).b*1.618,3)for i,j in combinations(T,2)))for T in C))
from fractions import Fraction
from functools import lru_cache
def diff(v,w):return tuple(a-b for a,b in zip(v,w))
def total(v,w):return tuple(a+b for a,b in zip(v,w))
def axes3(K,J):
 W,T=examine(K,J)
 if not W:return
 for H in T:
    for Q in product(W,repeat=3):
       m=[act(F[i],d)for i in H]
       n=[act(F[i],w)for i,(w,v)in zip(H,Q)]
       v=[(zero,)*3]+m+[diff(s,t)for s,t in zip(m,n)]
       if len(set(v))!=7:continue
       yield m,n,v,H,[x for w,x in Q]
def all_kj():
 for K in combinations(range(12),4):
   k=masks(K)
   if k[0]!=min(k[g]for g in Y[d]):continue
   L=[(i,j,l)for i,j,l in combinations(Y[d],3)if k[i]|k[j]|k[l]==ALL]
   if not L:continue
   for J in combinations(range(12),3):
      j=masks(J)
      if any(j[i]|j[r]|j[t]|j[h]==ALL for i,r,t in L for h in range(120)):
         yield K,J
def rank(vs):
 Q=[[Fraction(a)for t in v for a in (t.a,t.b)]for v in vs]
 r=0
 while Q:
    t=next((x for x in Q if any(x)),None)
    if t is None:return r
    Q.remove(t)
    r+=1;i=next(i for i,v in enumerate(t)if v)
    Q=[[x-y*v[i]/t[i]for x,y in zip(v,t)]for v in Q]
 return r
@lru_cache(None)
def degree(U):
 return (len(U),rank(U))
def find():
 count=Counter();best=Counter();D0=sorted(set(map(undir,D)),key=key)
 for K,J in all_kj():
   seen=set()
   for m,n,v,H,ls in axes3(K,J):
      S=frozenset(v)
      if S in seen:continue
      seen.add(S)
      p,r=degree(frozenset(map(undir,m+n)))
      count[p,r]+=1
      if r<=3:
         best[K,J]+=1
 print('types',count,'best',len(best),best.most_common(12))
 if not best:return
 K,J=best.most_common(1)[0][0]
 print(K,J)
 seen=set()
 for m,n,v,H,l in axes3(K,J):
    S=frozenset(v)
    if S in seen:continue
    seen.add(S)
    if degree(frozenset(map(undir,m+n)))[1]>3:continue
    print([D0.index(undir(x))for x in m+n])
