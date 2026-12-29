from collections import Counter
from itertools import product
import sys
def D(n):
 return [(x,y,z,n-x-y-z) for x in range(n+1) for y in range(n-x+1) for z in range(n-x-y+1)]
for arg in sys.argv[1:]:
 d=int(arg)
 W=D(d);T=D(8);S=D(8-d)
 A=[j for j,x in enumerate(W) if d in x]
 M=[sum(1<<i for i,x in enumerate(T) if all(h<=t for h,t in zip(w,x))) for w in W]
 cnt=Counter();n=0;mult=Counter()
 for line in open('tmp/small/m%d.list'%d):
    a=A+list(map(int,line.split()))
    P=[M[i] for i in a]
    H=[]
    for i,p in enumerate(P):
        for j,q in enumerate(P):
            if i!=j:p&=~q
        H.append(p.bit_count())
    cnt[max(H)]+=1;mult[sum(1 for h in H if h)]+=1;n+=1
 print('d',d,n,'max',sorted(cnt.items()),'nonzero',sorted(mult.items()))
