from itertools import product,permutations,combinations
from collections import Counter,defaultdict
from functools import lru_cache
import sympy as s
def mul(a,b):
 p,h=a;q,r=b
 return tuple(p[x] for x in q),h*r
def inv(a):
 p,h=a
 return tuple(p.index(i) for i in range(4)),h
def apply(a,x):
 p,h=a
 return tuple(x[p.index(i)]*h for i in range(4))
G=list(product(permutations(range(4)),[1,-1]))
I=G[0]
V=sorted(set(permutations((1,1,-1,-1))))
D=sorted(set(permutations((1,-1,0,0))))
P=sorted(set(permutations((3,-1,-1,-1))))
F=P+[tuple(-a for a in p)for p in P]
def conn(J):
 H={I};sz=0
 while sz!=len(H):
  sz=len(H);H.update(mul(x,y) for x in list(H) for y in J)
 return sorted(H)
def rank(J,dirs):
 M=s.Matrix([[sum(apply(g,d)==e for g in J)for d in dirs]for e in dirs])
 ker=M.nullspace()
 return [d for i,d in enumerate(dirs)if all(not x[i]for x in ker)]
def covers(J,H):
 R=[sum(1<<H.index(mul(a,g))for a in J)for g in H]
 @lru_cache(None)
 def hit(m):
  if not m:return 1
  b=m&-m
  return sum(hit(m^t)for t in R if b&t and t&m==t)
 return hit(2**len(H)-1)
def canon(J):
 return min(tuple(sorted(mul(mul(u,mul(inv(g),h)),inv(u))for h in J))for g in J for u in G)
if __name__=='__main__':
 seen=set()
 for a,b in combinations(G[1:],2):
  J=(I,a,b)
  H=conn(J)
  if len(H)%3:continue
  key=canon(J)
  if key in seen:continue
  seen.add(key)
  L=covers(J,H)
  if not L or rank(J,V):continue
  R=rank(J,F)+rank(J,D)
  if not R: R=[(0,0,0,0)]
  N=s.Matrix(R+[(1,1,1,1)]).nullspace()
  if N:print(len(H),L,a,b,[tuple(x) for x in N])
