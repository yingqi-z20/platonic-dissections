"""Checks for the odd bent-rod arguments. Python >=3.10, no dependencies."""
import sys
from collections import Counter
from itertools import product, combinations
from math import comb, floor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'smallgold'))
from check50 import (DD,D,G,C,base,direction,products,neg,perm,mul,p,q,one,
                     zero,dot,cross,Z,F,Q,P,QP,det,flat)
from verify import I

def labels(r=2):
    full=G|products([perm(neg)],G)
    rev=full-G
    assert len(G)==60 and len(rev)==60
    assert C=={g for g in G if direction(g)==base}
    J,K=({min(products([g],C))for g in S}for S in (G,full))
    assert len(J)==20 and len(K)==40 and len(K&G)==20
    assert products(J,C)==G and products(K,C)==full
    n=0
    for v,w in combinations(DD,2):
        cells={(zero,)*3:Counter()}
        for t,R in ((v,G),(w,rev)):
            H={h for h in R if direction(h)==t}
            assert len(H)==3
            cells[(zero,)*3].update(mul(j,h)for j,h in product(J,H))
            for i in range(1,r+1):
                y=tuple(Z(i)*a for a in t)
                assert y not in cells
                cells[y]=Counter(mul(k,h)for k,h in product(K,H))
        assert len(cells)==2*r+1 and all(c==Counter(full)for c in cells.values())
        n+=sum(c.total() for c in cells.values())
    assert n==190*(2*r+1)*120
    print(f'{20+40*r} placements on 190 direction pairs, {n} labels.')

def algebra():
    for k in range(3,102,2):
        r=k//2
        f=[1]+[2]*r
        # (X-1)(1+2a)=2X^(r+1)-X-1
        L=[a-b for a,b in zip([0]+f,f+[0])]
        assert L==[-1,-1]+[0]*(r-1)+[2]
        assert sum(f)==k and sum(i*a for i,a in enumerate(f))==r*(r+1)
        assert 4*r*(r+1)==k*k-1 and comb(k,2)==r*k
    assert [comb(5+j,3)for j in (2,1,0)]==[35,20,10]
    print('Integer rod identities sampled for 50 odd sizes, barycentric counts OK.')

s=QP*QP
gamma=(1/s+1)/3
b0=F('8.5')
a0=b0+2*gamma

def geometry():
    f1,f2,f3=(zero,p,one),(zero,p,-one),(p,one,zero)
    mat=[DD[i]for i in (9,2,5,0,1,4)]
    assert abs(det([flat(v)for v in mat]))==8
    assert dot(mat[0],cross(*mat[1:3])).sign()!=0
    assert tuple(a+b-c for a,b,c in zip(*mat[:3]))==DD[6]==(-p,zero,q)
    assert {f1,f2,f3}<=I
    u=tuple(a+b+c for a,b,c in zip(f1,f2,f3))
    assert {v for v in I if all((dot(u,v)-dot(u,w)).sign()>=0 for w in I)}=={f1,f2,f3}
    rows=[(one,-q,zero),(zero,one,-q),(q*q,)*3]
    assert [tuple(dot(row,t)for t in zip(f1,f2,f3))for row in rows]==mat[:3]
    assert [(x-y,y-z,z,x+y+z)for x,y,z in rows]==[
        (p,-q,zero,q*q),(-one,p,-q,q*q),(zero,zero,q*q,Z(3)*q*q)]
    assert QP/P==s and QP/s==P
    assert 240% (5*8*6)==0
    assert a0==F('7.5')+5*gamma-1/s and b0>6
    assert F('-4.75')/a0 < -s/4-F('.3')
    assert (F('-4.75')+(1+s)/6)/b0 < -s/4-F('.3')
    assert 0<s<1<P and P>F('1.5') and 2<1/s<3
    assert F('.75')*QP<F('.47') and F('.75')+F('.01')<Q(5,6)
    assert Q(1,3)+Q(2,5)<Q(3,4)
    print('Flag basis, fourth direction, six-dimensional lattice, all margin checks OK.')

def fl(x):
    j=floor(x.a+x.b*Q(1618034,10**6))
    while j>x:j-=1
    while j+1<=x:j+=1
    return j

def release():
    R=80
    n=0
    for a,b,t in product((Q(1,19),Q(1,2),Q(9,10)),repeat=3):
        D=-fl(F(t-3*b-a))
        prev={}
        for i in range(-45,82):
            r=R+3*i//2
            lo=-fl((i+a)/s+t)
            j0=(lo-i-D)//3
            assert i+3*j0+D<=lo<i+3*(j0+1)+D
            last=None
            for j in range(-60,85):
                k=max(lo,i+3*j+D)
                ct=max(0,r-max(j,j0))
                h=lo+5*(r-j0)if j<=j0 else 5*r+i+D-2*j
                assert k+5*ct==max(k,h)
                if last is not None:assert h<=last
                if j in prev:assert h>prev[j]
                prev[j]=last=h
                n+=1
    print(f'{n} integer release cases OK.')

def edge():
    drops=[(r if r<3 else r-2)for r in range(5)]
    assert drops==[0,1,2,1,2]
    for i in range(5):
        assert (i-drops[i])%5 in (0,2)
    assert [((w+3)-drops[(w+3)%5])%5 for w in (0,2)]==[2,0]
    for L in [300,301,450,777,1000]:
        for shift in range(3):
            right=L
            H={}
            for y in range((L-1-shift)//3,-6,-1):
                left=max(3*y+shift,-y)
                w=right-left
                assert w>=0
                m=w%5
                for x in range(right-drops[m],right):
                    is_bend=m>=3 and x==right-drops[m]
                    H[x]=y-3 if is_bend else y
                right-=drops[m]
            start=L*3//4
            assert right>=start
            used=0
            drops_count=0
            for x in range(start,L):
                top=H.get(x,-6)
                rest=top+1+start-used
                assert rest>=0
                used+=rest%5
                if x>start and top<H.get(x-1,-6):drops_count+=1
                assert used<=4+top-H.get(start,-6)+5*drops_count
                assert used<=L//3+45 and used<start-9
    print('Five greedy states, two transitions and 15 corner simulations OK.')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Do not disable assertions')
    labels()
    algebra()
    geometry()
    release()
    edge()
