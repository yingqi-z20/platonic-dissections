from isolate import *
from collections import Counter
from sample import records
from geometry import *
from functools import cache
D4=list(product((1,-1),repeat=2))
def rev(n,r):
  x=(1,)+D4[n]
  v=tuple(x[abs(i)-1]*(1 if i>0 else -1) for i in G[r])
  return D4.index(tuple(i*v[0]for i in v[1:]))
@cache
def AX(i):
 S=[tuple(j for j in range(48)if mask>>j&1)for mask in map(int,open('red.out').readlines()[i+1].split())]
 A,B,C=S; H=closure(A+right(B,I[B[0]])+right(C,I[C[0]]))
 [j]=[i for i in range(4)if all(rev(i,h)==i for h in H)]
 return j,rev(j,B[0]),rev(j,C[0])
def report(R,s):
 n,b,c=AX(s)
 Q=[(max(0,-r[3]-i*r[4]-j*r[5]),max(0,-r[6]-i*r[7]-j*r[8]))for i,j in D4 for r in [tuple(map(sum,zip(*R)))]]
 return (n,b,c),tuple('B'if u>v else 'C'if v>u else '=' for u,v in Q),Q
if __name__=='__main__':
 seen=set()
 for p in range(4):
  for i,R,[s]in records(open(f'i21_{p}.in')):
    if(i,s)not in seen:print(i,s,*report(R,s));seen.add((i,s))
