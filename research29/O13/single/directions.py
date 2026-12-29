from classes import *
from itertools import product
def axis(A):
 for x in product((1,-1),repeat=2):
  d=(1,)+x
  if all(abs(sum(i*j for i,j in zip(d,apply(h,d))))==3 for h in A):
    return d
def first(x):
 return tuple(a*x[0] for a in x)
def points(T):
 A,B,C=map(unpack,T)
 d=axis(A);b=first(apply(B[0],d));c=first(apply(C[0],d))
 assert set(map(lambda h:first(apply(h,d)),C))=={c}
 assert set(map(lambda h:first(apply(h,d)),B))=={b}
 return d,b,c
def cases(initp='t'):
 T=init()
 for j in range(4):
  for i,R,S in records(open(f'{initp}{j}.out')):
   for g in S:
    s=T[g]
    if info(s)!=(12,12,6,12):continue
    d,b,c=points(s)
    yield i,g,R,s,d,b,c
def dot(v,x):
 return sum(i*j for i,j in zip(v,x))
if __name__=='__main__':
 K=Counter()
 for i,g,R,s,d,b,c in cases():
  x=[2*dot(c,r[6:])-dot(c,r[3:6])for r in R]
  K[(d==b,d==c,b==c, 0 if min(x)>-1 and max(x)>0 else 2 if max(x)<=0 else 1)]+=1
 print(K)
