"""Exact finite checks for the D140 reduction to D50 and the seven-site boundary lemmas.
Run with Python >=3.10 without -O. No third-party software or exploratory code.
"""
from pathlib import Path
from itertools import product, combinations
from collections import Counter
from math import floor
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'smallgold'),str(ROOT/'golden')]
from check50 import (det,D,DD,base,G,C,idx,direction,products,mul,perm,neg,
                      basis,S,DEN,plus,Z,one,zero,p,q,dot,cross,QP,P,Q,F)

def labels():
    full=G|products([perm(neg)],G)
    rev=full-G
    choose=lambda S: {min(products([u],C))for u in S}
    J,K=choose(G),choose(full)
    assert len(G)==60 and len(full)==120 and len(C)==3
    assert C=={h for h in G if direction(h)==base}
    assert len(J)==20 and len(K)==40 and len(K&G)==len(K&rev)==20
    assert products(J,C)==G and products(K,C)==full
    n=0
    for s,t in combinations(DD,2):
        points={(zero,)*3:[]}
        for v,H in [(s,G),(t,rev)]:
            T={h for h in H if direction(h)==v}
            assert len(T)==3
            points[(zero,)*3].extend(mul(j,h)for j,h in product(J,T))
            for i in range(1,4):
                u=tuple(Z(i)*w for w in v)
                assert u not in points
                points[u]=[mul(k,h)for k,h in product(K,T)]
        assert len(points)==7
        assert all(Counter(m)==Counter(full)for m in points.values())
        n+=1
    assert n==190
    print('F / C3: 20 + 3*40 isometries. All 190 straight and bent rods passed, 159600 labels.')

def algebra():
    # Represent polynomials in X and Y as dicts. Verify the signed identity for 7.
    def rod(s,t):
        return {(0,0):1,**{(i*u,i*v):1 for u,v in [s,t]for i in range(1,4)}}
    x=(1,0);y=(0,1)
    out=Counter()
    for t,c in [(rod(x,y),1),(rod(x,(0,-1)),1),(rod(y,(0,-1)),-1)]:
        assert len(t)==7
        for i,b in enumerate([3,6,2,-2,8,4]):
            for j,k in t:out[j+i,k]+=b*c
    for i,b in enumerate([4,-16,-8]):
        for j in range(7):out[j+i,0]+=b
    assert out==Counter({(0,0):7})
    assert DEN==8 and len(S)==20
    assert all(S[v]==tuple(int(j==i)for j in range(6))for i,v in enumerate(basis))
    assert dot(basis[0],cross(*basis[1:3])).sign()
    external=[S[DD[i]]for i in (0,2,3,4,5,7)]
    assert det(external)==-1
    assert external==[(0,0,0,1,0,0),(0,0,0,0,1,0),(1,0,0,-1,1,0),
                      (0,0,0,0,0,1),(0,1,1,0,1,0),(1,0,-1,0,0,-1)]
    for g in external:
        T=next(t for t in external[:2]if len({(0,)*3,*[tuple(i*u for u in v[3:])for v in (g,t)for i in (-3,-2,-1,1,2,3)]})==13)
        assert T in external[:2]
    # 1+2a(1+t) = 7+12t+8t^2+2t^3, with 12 a unit modulo 7.
    from math import comb
    assert [int(k==0)+sum(2*comb(i,k)for i in range(1,4))for k in range(4)]==[7,12,8,2]
    assert pow(12,-1,7)==3
    print('Determinant 8, external unimodular basis, distinct boards and signed identity for 7 passed.')

R=QP*QP*QP
lam=7-1/R
b0=F('11.5')
a0=b0+lam*QP
def chamber():
    r=q*q*q
    forms=[(one,zero,zero),(zero,one,zero),(-p,-p*p,one),(one,zero,p)]
    rows=[[dot(f,v)for v in basis[:3]]for f in forms]
    assert rows==[[-one,p,zero],[-one,zero,q],[Z(2)*p*p,-Z(2)*p,zero],[r*p*p,r*p*p,p*p]]
    assert tuple(q*a+b-q*c for a,b,c in zip(*basis[:3]))==(one,-one,-one) in D
    assert R==1/(2*P+1) and 1/R==4+R and R*(1+QP)==QP*QP
    assert 4<1/R<5 and a0==F('10.5')+7*QP-P and 3*lam<b0
    assert F('-6.75')/a0 < -QP/4-F('.3')
    assert (F('-6.75')+lam*QP*QP/4)/b0 < -QP/4-F('.3')
    assert 1-R*(F('.5')+R)>F('.82')
    assert R+7*R*R<F('.64') and F('.75')*QP<F('.47')
    print('Flag, auxiliary direction, release slopes and corner bounds passed.')

def fl(x):
    j=floor(x.a+x.b*Q(1618034,10**6))
    while j>x:j-=1
    while j+1<=x:j+=1
    return j
def release():
    n=0
    for a,b,t in product((Q(1,7),Q(5,6)),repeat=3):
        M=40
        d={j:-fl(-(j+b)/R-a+t)for j in range(-80,85)}
        W={}
        for i in range(-40,45):
            h=-fl(P*(i+a)+t)
            j0=max(j for j,v in d.items() if i+v<=h)
            f=M+3*i//2
            for j in range(-70,75):
                start=max(h,i+d[j])
                count=max(0,f-max(j,j0))
                cut=h+7*(f-j0)if j<=j0 else i+d[j]+7*(f-j)
                assert start+7*count==max(start,cut)
                if (i-1,j)in W:assert cut>=W[i-1,j]+2
                if (i,j-1)in W:assert cut<=W[i,j-1]
                W[i,j]=cut
                n+=1
    print('Release examples:',n)

def transitions():
    table=[]
    for a in range(7):
        loss=a-3 if a>=4 else a
        t=3 if a>=4 else 0
        assert 0<=loss<=3
        table.append((loss,(a-loss+4)%7,(a-loss+5)%7))
        assert table[-1][1:]==((0,1)if a>=4 else(4,5))
    # For the true upper edge, two rows per cycle. With increments 4/5,
    # count extra dropped columns plus adverse height changes.
    for a,b in product([4,5],repeat=2):
        loss=table[a][0]+table[(3+b)%7][0]
        assert loss==1+(a-4)+(b-4)
    print('Discard and next-width residues (increments 4/5):',table)

def corner_examples():
    # Virtual coordinates here: x increases inwards, y decreases downwards.
    # Track column heights and prefix lengths before reception.
    n=0
    for L0 in (960,1871,2320):
        for offset in [Q(0),Q(1,5),Q(11,13)]:
            K0=8; U=3*L0//4; low=-U; cap=fl(R*(L0-1)+offset)
            left={y:max(0,-fl((F(offset)-y)/R))for y in range(-K0,cap+1)}
            end=L0
            top=[None]*L0
            bad=0
            for y in range(cap,-K0-1,-1):
                l=left[y]
                assert l<=end
                rem=(end-l)%7
                bend=rem>=4 and y>0
                for j in range(rem-4 if bend else rem):
                    end-=1
                    top[end]=y
                if bend:
                    end-=1
                    assert end-l>=3 and (end-l-3)%7==0
                    top[end]=y-4
                else:assert (end-l)%7==0
            assert end>U
            top[:end]=[-K0-1]*end
            s=low
            for u in range(U,L0):
                v=top[u]
                if u>U and v<top[u-1]:bad+=1
                assert v>=s-1
                s+=(v-s+1)%7
                assert (v-s+1)%7==0 and s<=v+1
            assert s<-L0//15
            assert bad<=R*R*L0+3
            n+=1
    print('Corner examples:',n)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    labels();algebra();chamber();release();transitions();corner_examples()
