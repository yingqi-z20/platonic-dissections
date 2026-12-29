from collections import Counter
from itertools import permutations
def parts(k,a=1):
 if not k:yield ()
 for j in range(a,k+1):
    for x in parts(k-j,j):yield (j,)+x
def norm(A):return sum(x*x for x in A)
def ways(L):
 # Remap first occupied to 0 and another to 1 in each table separately. Difference profiles invariant up to multiplication.
 T=Counter()
 for W in permutations(range(2,13),len(L)-2):
    A=(0,1)+W
    if any(A[i]>A[i+1] and L[i]==L[i+1] for i in range(1,len(L)-1)):continue
    v=[0]*6
    for i,a in enumerate(A):
       for j,b in enumerate(A[:i]):
          d=abs(a-b);v[min(13-d,d)-1]+=L[i]*L[j]
    T[tuple(v)]+=1
 return T
def cycle(x):
 return tuple(x[min(2*i%13,13-2*i%13)-1]for i in range(1,7))
for m in range(7,13):
 n=13-m
 for P in parts(m):
  for Q in parts(n):
    if len(P)<2 or norm(P)-norm(Q)!=13*(m-n):continue
    X,Y=ways(P),ways(Q)
    V=set(Y)
    for _ in range(5):V|={cycle(t)for t in V}
    print(P,Q,len(X.keys()&V))
