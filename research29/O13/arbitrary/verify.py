"""Enumerate necessary integer data when only one of two groups is aligned."""
from counts import *
from time import monotonic

def full(L):
    return any(dot(x,cross(y,z)) for x,y,z in combinations(L,3))

def check():
    for b in [2,3,4,6,8]:
        a=13-b
        out=Counter()
        total=direct=0
        for z in combinations_with_replacement(range(9),3):
            n=z[::-1]
            if sum(n)*b!=48:continue
            for C in axes(b,n):
                total+=1
                for m in candidates(C,a,b):
                    direct+=1
                    if not cone(C,m):continue
                    assert full(C)
                    # An unused source has n_j=0 and we can omit its column.
                    for j in range(3):
                        if n[j]:continue
                        x,y=[k for k in range(3) if k!=j]
                        assert full([(w[x],w[y],u)for w,u in zip(C,m)])
                    out[n]+=1
        print(b,total,direct,sum(out.values()),out,flush=True)
        assert (total,direct,sum(out.values()))=={
            2:(5,0,0),3:(11,0,0),4:(94,12,3),6:(427,48,12),8:(5277,702,230)
        }[b]
    print('all residual incidence matrices have rank three and require all three sources')
if __name__=='__main__':
    if not __debug__:raise RuntimeError("enable assertions")
    t=monotonic()
    check()
    print('seconds',round(monotonic()-t,2))
