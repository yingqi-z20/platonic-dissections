from itertools import combinations
from collections import Counter
from verify import weight,necessary
def profiles(k,prev=(0,0)):
 if not k:yield ();return
 for n in range(1,k+1):
    for i in range(n+1):
        x=(i,n-i)
        if x<prev:continue
        for s in profiles(k-n,x):yield (x,)+s
def solutions(k=13,c=1):
 for S in profiles(k):
    r=sum(p-q for p,q in S)
    if r<=0 or not any(min(v)for v in S):continue
    if sum((p+q)//2 for p,q in S)<(3 if c==1 else 2):continue
    z=sum((p-q)*(p+q)for p,q in S)
    v=[weight(x,y)for x,y in combinations(S,2)]
    if sum(w%2 for w in v)<(k-1)//2:continue
    if not necessary(v,(k-1)//2)and z==r:continue
    yield S,r,z,v
if __name__=='__main__':
 U=Counter();V=Counter()
 for S,r,z,v in solutions():
    n=len(S)
    if z==r:U[len(S),sum(sum(x)==1 for x in S)]+=1
    else:V[r,z]+=1
 print(U,sum(U.values()),len(V))
def cyclic(k=13,c=1):
 for S,r,z,v in solutions(k,c):
    if z!=r:continue
    T=tuple(sorted(S,key=lambda v:-sum(abs(weight(v,x))for x in S)))
    yield T
def emit(k=13,c=1):
 for j,T in enumerate(cyclic(k,c)):
    print(k,j,len(T),sum(p-q for p,q in T),*sum(T,()))
