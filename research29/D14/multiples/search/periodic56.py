"""Linear projection into a strip of 3 layers, open ends."""
import pair56 as P
from itertools import combinations_with_replacement, product
from collections import Counter
def allowed(axes,S):
    mask={}
    for q,p in product(range(S),repeat=2):
        if abs(q-p)!=1:continue
        for C in sorted([tuple(sorted(U))for U in P.C]):
            xs=[sum(u*v for u,v in zip(x,axes))for x in C]
            m=min(xs)
            if len(set(xs))!=6:continue
            key=sum(1<<(S*(x-m)+q)for x in xs) | (1<<(-S*m+p))
            mask[key]=(C,q,p,-m)
    return mask
def test(A,S=3,N=70,bound=200000):
    masks=allowed(A,S)
    if not masks:return
    front=[{0:None}]
    groups={1<<g:[]for g in range(S)}
    for m in masks:groups[m&-m].append(m)
    for j in range(N):
        seen={}
        def step(v,p):
            b=(v+1)&~v
            if b>=1<<S:
                seen.setdefault(v>>S,(old,p))
                return
            for t in groups[b]:
                if t&v:continue
                step(t|v,p+(t,))
        for old in front[-1]:
            step(old,())
            if len(seen)>bound:return 'limit',j
        if not seen:return 'none',j
        front.append(seen)
        if 0 in seen:
            u=0;M=[]
            for stage in front[:0:-1]:
                u,v=stage[u]; M.append(v)
            return 'yes',M[::-1]
    return 'last',len(seen)
if __name__=='__main__':
 for A in sorted(combinations_with_replacement(range(1,8),3),key=lambda x:(max(x),sum(x))):
    r=test(A,S=3,N=70,bound=90000)
    if r:
        print(A,r,flush=True)
        if r[0]=='yes':break
