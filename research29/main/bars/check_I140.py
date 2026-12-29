from collections import defaultdict
from itertools import product
from check_I100 import labels
STEPS={(s,0,0) for s in (-1,1)}|{(0,s,0) for s in (-1,1)}|{(0,0,s) for s in (-1,1)}|{(s,s,-s) for s in (-1,1)}
MICRO=[((0,0,-1),(0,1,0),(1,0,0)),((0,3,-2),(0,1,0),(1,0,0)),((3,3,-3),(0,1,0),(-1,-1,1))]

def run(h,n,m):
    W=13*h*m+20
    top=[[(n-y-x)//3 for y in range(W)]for x in range(h)]
    home=[[]for x in range(h)]
    cnt=0
    for i in range(h*m):
        row=i%h
        x0=row if row+3<h else row-3
        y0=13*i+(n-x0-13*i)%3
        z0=(n-y0-x0)//3
        mask=defaultdict(set)
        for p,u,v in MICRO:
            assert u!=v and {u,v}<=STEPS
            center=tuple(a+b for a,b in zip(p,(x0,y0,z0)))
            cells=[center]+[tuple(a+d*b for a,b in zip(center,step))
                              for step,d in product((u,v),range(1,4))]
            for x,y,z in cells:
                assert 0<=x<h and 0<=y<W and z not in mask[x,y]
                mask[x,y].add(z)
        assert sum(map(len,mask.values()))==21
        for (x,y),Z in mask.items():
            t=top[x][y]
            assert Z==set(range(t+1-len(Z),t+1))
            top[x][y]-=len(Z)
        for x in [x0,x0+3]:
            assert top[x][y0+3:y0+10]==[z0-3-(x==x0+3)]*7
        home[row].append(y0+3)
        cnt+=3
    for x,A in enumerate(top):
        def level(l,r,k):
            nonlocal cnt
            assert (r-l)%7==0 and min(A[l:r])==max(A[l:r])>=k
            cnt+=(A[l]-k)*((r-l)//7)
            A[l:r]=[k]*(r-l)
        l=home[x][0]
        r=l+7
        def advance(right):
            nonlocal cnt,l,r
            i=r if right else l-1
            t=max(0,(A[i]-A[l]+6)//7)
            A[i]-=7*t
            cnt+=t
            level(l,r,A[i])
            s=1 if right else -1
            l+=s
            r+=s
        for b in home[x][1:]:
            while r<b:advance(True)
            assert r==b
            z=min(A[l],A[r])
            level(l,r,z)
            level(r,r+7,z)
            r+=7
        while l>0:advance(False)
        assert r==7*m and len(set(A[:r]))==1
    z=min(A[0]for A in top)
    for A in top:
        cnt+=(A[0]-z)*m
        A[:7*m]=[z]*(7*m)
    assert sum((n-x-y)//3-top[x][y]for x,y in product(range(h),range(W)))==7*cnt
    return cnt

if __name__=='__main__':
    if not __debug__:raise SystemExit('Do not disable assertions')
    labels(3)
    R=[run(*params)for params in product([6,7,14,70],range(3),[1,3,5])]
    print(len(R),'finite edge trials OK,',sum(R),'rod placements in total.')
