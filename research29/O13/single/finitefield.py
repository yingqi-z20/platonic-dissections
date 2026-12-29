from center import *
from time import monotonic
def reduced(s,n0):
    A,B,C,H,n,b,c=info(s)
    def gen(L):
        out=[]; z=[None]*48
        for j in range(48):
            if z[j]is not None:continue
            W=right(L,j)
            for g in W:z[g]=len(out)
            out.append(W)
        return out,z
    L,ir=gen(H)
    J,a=gen(right(C,I[C[0]]))
    U,d=gen(right(B,I[B[0]]))
    assert len(L)==4 and len(U)==12 and len(J)==16
    pair=[{a[P[g][h]]for g in A}for h in range(48)]
    assert all(len(x)==2 for x in pair)
    def bit(v):return sum(1<<g for g in v)
    dist=[]
    for j,X in enumerate(L):
        dist.append(bit({a[h]for h in X})+bit({16+d[h]for h in X}))
    rows=[(bit(pair[j]),1<<a[P[C[0]][j]],1<<(16+d[P[B[0]][j]]),mul(j,n0))for j in range(48)]
    return dist,rows
def limited(V,W,R):
    D,rows=R
    F={}
    def add(x,y):
        while x or y:
            k=(x|y)&-(x|y)
            if k not in F:
                if y&k:
                    if x&k:x,y=y,x^y
                    else:x,y=x^y,x
                assert x&k and not y&k
                F[k]=(x,y)
                return True
            a,b=F[k]
            if x&k:x^=a;y^=b
            if y&k:x^=b;y^=a^b
        return False
    for d in D:add(d,0)
    for a,c,b,n in rows:
        w=dot(W,n)%3;v=dot(V,n)%3
        add(a^(b if v!=1 else 0)^(c if w!=1 else 0),(b if v!=0 else 0)^(c if w!=0 else 0))
    return add(65535,0)
if __name__=='__main__':
 for s in (7825,11154,12445):
    for n in [(1,0,0),(1,1,1),(1,1,0),(1,2,3)]:
        R=reduced(s,n)
        M=[(v,w)for v in product(range(3),repeat=3)for w in product(range(3),repeat=3)if limited(v,w,R)]
        print(s,n,len(M),M[:2],flush=True)
