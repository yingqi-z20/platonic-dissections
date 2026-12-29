import sys
from collections import Counter
from math import comb
def read(r,fn):
    d=''.join(open(fn).read().split())
    u=0
    for i in range(r+1):
        for j in range(r+1-i):
            for k in range(r+1-i-j):
                m=(1 if d[u]=='.' else 3)
                yield (i,j,k),d[u:u+m]
                u+=m
    assert u==len(d)
def report(d,r):
    n=0;t=0
    for i in range(r+1):
        n+=d[i]
        if i%5==0 or i==38 or i==r:
            a=comb(i+3,3)
            print('%3d %7d  %8.2f   %8.1f'%(i,n,n-a*3/11,(n-a*3/11)*11/(i+1)**2*100))
if __name__=='__main__':
    for f in sys.argv[2:]:
        r=int(sys.argv[1]);print(f);report(Counter(sum(x) for x,l in read(r,f) if l=='.'),r)
