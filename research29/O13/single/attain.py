from measured import *
from functools import cache

@cache
def moves(s):
    A,B,C,H,n,b,c=info(s)
    out=[]
    for T,M,j in [(C,A,1),(B,H,0)]:
        rows=set()
        for h in M:
            W=tuple(sorted(P[I[g]][P[h][T[0]]]for g in T))
            if 0 not in W:rows.add(W)
        out += [(j,r)for r in sorted(rows)]
    return out
def test(s,V,W,step=4,grids=5):
    A,B,C,H,n,b,c=info(s)
    T=(V,W)
    R=moves(s)
    vf,wf=[[dot(f,t)for i in range(4) for f in [face(i)]]for t in T]
    if wf[b]<=vf[b] or vf[b]<=0 or wf[c]<=0:return
    low=[max(x,y)for x,y in zip(vf,wf)]
    low[c]=2*wf[c]
    assert all(w>=0 for w in low)
    M=max(*vf,*wf)
    @cache
    def bound(x,j):
        u=x[:3];v=x[3:]
        q=0
        for i in range(4):
            f=face(i)
            a=dot(f,u);z=dot(f,v)
            for w,d in [(z,grids-a),(low[i]-z,grids+a)]:
                if w>0:
                    if not d:return 99999999
                    q=max(q,2*w*grids/d)
        if j>0:
            for t,r in R:
                d=add(v,T[t],-1)
                cost=min(bound(mul(g,u)+add(T[t],mul(g,d)),j-1)for g in r)
                q=max(q,cost)
        return q
    best=0;desc=None
    for x in range(grids+1):
        for y in range(x+1):
            z=grids-x-y
            if z<0 or y<z:continue
            u=tuple(v*w for v,w in zip((x,y,z),face(n)))
            val=min(bound(mul(h,u)+(0,0,0),step)for h in A if mul(h,face(n))==face(n))
            if val>best:best=val;desc=(x,y,z)
    return round(best/M,4),desc,bound.cache_info().currsize
if __name__=='__main__':
    from contextlib import redirect_stdout
    from io import StringIO
    with redirect_stdout(StringIO()):L=audit21()
    seen=set()
    for i,R,[s],W in L:
        if (i,s)in seen:continue
        seen.add((i,s))
        r=arithmetic(R,sample(W))
        v,w=tuple(tuple(int(round(-x*10000))for x in r[j:j+3])for j in (3,6))
        print(i,s,test(s,v,w,3,6),flush=True)
