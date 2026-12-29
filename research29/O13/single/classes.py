from generate import *
from sample import *

def unpack(x):return tuple(i for i in range(48) if x>>i&1)
def info(S):
 A,B,C=map(unpack,S)
 D=right(C,I[C[0]]);E=right(B,I[B[0]])
 return len(closure(A+E+D)),len(closure(E+D)),len(closure(A+D)),len(closure(A+E))
def parts(S):
 A,B,C=map(unpack,S)
 X=[right(Q,I[Q[0]])for Q in (A,B,C)]
 def group(i):
  U=(A,B,C)[i];b=U[0]
  P=set(X[(i+1)%3])&set(X[(i+2)%3])
  F=closure(tuple(P)+X[i])
  return tuple(sorted({bits(left(I[b],right(X[i],P0)))for P0 in right(F,b)}))
 return tuple(group(i)for i in range(3))
def init():
 f=open('red.out');n=int(next(f).split()[2])
 return [tuple(map(int,next(f).split()))for i in range(n)]
if __name__=='__main__':
 T=init();K=[info(s)for s in T];p=[parts(s)for s in T]
 for k in sorted(set(K)):
  F=Counter(x for j,x in enumerate(p)if k==K[j])
  print(k,tuple(map(len,next(iter(F)))),len(F),sum(F.values()))
