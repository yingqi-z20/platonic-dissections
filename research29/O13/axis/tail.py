from collections import Counter
from itertools import combinations,product
from math import gcd

def profiles(k,minsize=2,upto=None):
 if k==0:
  yield ()
  return
 for n in range(minsize,k+1):
  for p in range(n+1):
   pair=(p,n-p)
   if upto and pair<upto:continue
   for T in profiles(k-n,minsize,pair):
    yield (pair,)+T

def eligible(k):
 for S in profiles(k):
  R=sum(p-q for p,q in S)
  if R<=0 or sum(p*p-q*q for p,q in S)!=R:continue
  m=sum(((p%2)+(q%2))for p,q in S)
  D=[p*r-q*s for (p,q),(r,s)in combinations(S,2)]
  if sum(x%2 for x in D)<(k-1)//2:continue # odd support
  if sum(x>0 for x in D)<(k-1)//2:continue
  yield S

if __name__=='__main__':
 for k in [9,11,13,17,19,23]:
  C=list(eligible(k))
  print(k,len(C),Counter(len(x)for x in C),flush=True)
  if k<=19:print(*C[:5],sep='\n')

def parts(n):
 if n==1:yield (0,);return
 for S in parts(n-1):
  for j in range(max(S)+2):
   yield S+(j,)

def cluster(k,S):
 r=sum(p-q for p,q in S)
 A=[(i,j,p*x-q*y)for i,(p,q)in enumerate(S)for j,(x,y)in enumerate(S[:i])if p*x!=q*y]
 for c in parts(len(S)):
  D=[v for i,j,v in A if c[i]==c[j]]
  if sum(D)==(k-1)//2*r and sum(v%2 for v in D)>=(k-1)//2 and sum(v>0 for v in D)>=(k-1)//2:yield c
