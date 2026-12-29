from generate import *
from sample import records
from functools import cache
from collections import Counter
from itertools import product
@cache
def read():
 with open('red.out')as f:
    n=int(next(f).split()[2])
    return [tuple(tuple(j for j in range(48)if mask>>j&1)for mask in map(int,next(f).split()))for i in range(n)]
@cache
def arrangement(g):
 A,B,C=read()[g]
 b,c=B[0],C[0];U=right(B,I[b]);J=right(C,I[c]);H=closure(U+J)
 assert len(H)==12 and set(A)<=set(H) and set(J)<=set(A)
 return [
    (left(I[b],B),left(I[b],right(H,b))),
    (left(I[c],C),left(I[c],right(A,c)))]
def mag(d,x):
 return sum(i*j for i,j in zip(d,x))
def head(R,g,p,rounds=8):
 k=len(R)
 dirs=sorted({apply(h,p) for h in range(48)})
 L=arrangement(g)
 data=[]
 for i,(U,H) in enumerate(L,1):
    u={d:tuple({apply(m,d) for m in U})for d in dirs}
    h={d:tuple({min(u[apply(m,d)])for m in H})for d in dirs}
    shift={d:tuple(-mag(d,r[3*i:3*i+3]) for r in R)for d in dirs}
    data.append((u,h,shift))
 def reduce(Q):
    return {v for v in Q if not any(w!=v and all(i>=j for i,j in zip(w,v))for w in Q)}
 s={d:reduce({tuple(0 for r in R)}|{scale(z[d],-1)for u,h,z in data}) for d in dirs}
 low=s.copy()
 front={d for d in dirs if d[0]==max(map(abs,d))}
 def update():
    for d in dirs:
       N=set(s[d])
       for u,h,z in data:
          for t in h[d]:
             opts=[{lin(v,z[y])for v in s[y]}for y in u[t]]
             for f in product(*opts):
                w=lin(tuple(map(min,zip(*f))),z[d],-1)
                N.add(w)
       T=reduce(N)
       if d in front:
          if any(min(v)>=0 and max(v)>0 for v in T):return False
          T={tuple(0 for r in R)}
       if len(T)>8:T=set(sorted(T,key=lambda v:(-sum(v),v))[:8])
       s[d]=T
    return True
 it=-1
 for it in range(rounds):
    b=s.copy()
    if not update():return 'kill'+str(it),s
    if s==b:break
 return (('same' if s==low else 'more')+str(it)),s
def rows(label='aa'):
 for j in range(4):
    for i,R,S in records(open(f'{label}{j}.out')):
       for g in S:yield i,R,g
if __name__=='__main__':
 for p in [(1,1,1),(1,1,0),(1,0,0),(2,1,0),(2,1,1),(2,2,1)]:
    print(p,Counter(head(R,g,p)[0] for i,R,g in rows()),flush=True)
