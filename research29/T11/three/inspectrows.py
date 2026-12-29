from itertools import permutations, combinations
from collections import Counter
from pathlib import Path
G=tuple(permutations(range(4)))
Id=G[0]
def sel(m):return [g for i,g in enumerate(G) if (m>>i)&1]
def inv(x):return tuple(x.index(i) for i in range(4))
def mul(x,y):return tuple(x[i] for i in y)
def labels(l):
    a,b,c,j,k,*r=map(int,l.split())
    u,w=r[:4],r[4:]
    if j:a,b=b,a
    A,B,C=map(sel,(a,b,c))
    q,= [i for i in range(4) if len({g[i] for g in C})==1]
    ms={mul(inv(y),x) for x in A for y in B if x[k]==y[k]}
    rot={mul(inv(x),y) for x in B for y in B if x[k]==y[q]}
    assert len(rot)==1
    return k,q,A,B,C,u,w,ms,next(iter(rot))
def shape(u):return ''.join(map(str,sorted(u)))
def leftover():
    for fn in ('last','degree2','degree3'):
        for line in Path('tmp/three/'+fn+'.list').read_text().splitlines():
            k,q,A,B,C,u,w,ms,D=labels(line)
            if u.count(max(u))==1:yield line
def sign(g):return sum(a>b for a,b in combinations(g,2))%2
def typ(A):return 'C' if any(sign(x)!=sign(A[0]) for x in A) else 'V'
if __name__=='__main__':
    cnt=Counter()
    for line in leftover():
        a,q,A,B,C,u,w,ms,D=labels(line)
        k=shape(w),shape(u),u[a],a==q
        cnt[k]+=1
    print('all',sum(cnt.values()))
    for x in sorted(set(k[:2] for k in cnt)):
        print(x,sorted((k[2:],v) for k,v in cnt.items() if k[:2]==x))
