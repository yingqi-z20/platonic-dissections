"""Replay high-dimensional tests, or audit the saved split logs for continuity."""
from pathlib import Path
from collections import Counter
from tempfile import TemporaryDirectory
from subprocess import run
import sys
from sample import records
from counts import rank
from generate import cones,G,ev,closure,right,I
D=Path(__file__).resolve().parent
phases=[
 ('i','sweep',1,120,100),
 ('j','sweep',2,117,260),
 ('k','gate',2,242,310),
 ('l','gate',3,139,610),
 ('m','gate',3,218,2300),
 ('n','branch',3,204,1330,22,38),
 ('o','branch',4,162,2350,32,65),
 ('p','deeper',4,233,4200,48,102),
 ('s','clip',5,169,7800,52,105),
 ('t','clip',6,182,14800,78,155),
 ('u','power',6,193,12600,91,212),
 ('v','around',4,176,3950,80,210),
 ('w','reach',5,190,5850,94,252),
 ('x','reach',6,175,15300,100,262),
 ('y','reach',7,169,31300,123,325),
 ('z','reach',7,188,53800,148,476),
 ('aa','reach',8,163,79500,182,651),
 ('ab','pole',10,104,70800,177,622),
 ('ac','compact',9,191,162000,227,883),
 ('ad','compact',10,183,346000,268,977),
]
def orbit(T):
    A,B,C=[tuple(j for j in range(48)if mask>>j&1)for mask in T]
    U=right(B,I[B[0]]);J=right(C,I[C[0]])
    H=set(closure(A+U+J))
    assert len(H)==12 and H==set(closure(U+J))
    assert len(U)==4 and len(J)==3 and set(J)<=set(A)==set(closure(A))
    assert len(set(ev(g,1)for g in A))==6
    assert 7 in H
    from itertools import product
    faces=[(1,v,w)for v,w in product((1,-1),repeat=2)]
    def act(h,d):
        b=[d[abs(j)-1]*(1 if j>0 else -1)for j in G[h]]
        return tuple(z*b[0]for z in b)
    [d]=[d for d in faces if all(act(h,d)==d for h in H)]
    [b]=set(act(g,d)for g in B);[c]=set(act(g,d)for g in C)
    assert b!=c
    return int(d==b),int(d==c),int(7 in A)
def note(label,L):
    print(label,len(L),sum(len(S)for i,R,S in L),dict(sorted(Counter(rank(R)for i,R,S in L for _ in range(1)if S).items())),flush=True)
def end(L,T):
    print("regions",Counter(rank(R)for i,R,S in L),"pairs",Counter(rank(R)for i,R,S in L for g in S),flush=True)
    U=sorted({g for i,R,S in L for g in S})
    cats={g:orbit(T[g])for g in U}
    print("orientation tables",len(U),"categories",Counter(cats[g]for i,R,S in L for g in S),flush=True)
def audit(last):
    rays=list(cones())
    assert len(rays)==7504
    with open(D/'red.out')as f:
        n=int(next(f).split()[2]);assert n==13184
        T=[tuple(map(int,next(f).split()))for j in range(n)]
    print("audit saved logs only, no replay")
    for label,*_ in phases:
        rows=[]
        for j in range(4):
            N=M=0
            with open(D/f'{label}{j}.log')as f:
                if label=="i":L=[(i,rays[i],None)for i in range(1876*j,1876*(j+1))]
                else:L=[(i,R,S)for i,R,S in prev if i//1876==j and len(R)>=(3 if label=="k" else 4 if label=="m" else 1)]
                with open(D/f'{label}{j}.out')if label!='i' else open(D/'red.out')as g:
                    it=records(g)
                    for (i,R,S),s in zip(L,f,strict=True):
                        u,k,_,_,c,track,_=s.split()
                        c=int(c);assert int(u)==i and int(k)==len(R)
                        N+=len(S) if S is not None else n
                        M+=c;assert 0<=c<=n and track==f'{M}/{N}'
                        if not c:continue
                        if label=='i':V=range(c)
                        else:
                            a,X,V=next(it);assert (a,X)==(i,R)
                            assert len(V)==c and sorted(set(V))==V and min(V)>=0 and max(V)<n
                            if label!='j':assert set(V)<=set(S)
                        rows.append((i,R,V))
                    if label!='i':assert next(it,None)is None
        note(label,rows);prev=rows
        if label==last:break
    assert label==last
    end(rows,T)
def replay(last,only,part):
    from verify3 import create, prepare, stage, sweep
    with TemporaryDirectory(dir=D)as w:
        tmp=Path(w)
        T=create(tmp)
        prepare(tmp,sorted(set(m for l,m,*_ in phases if m!='sweep')))
        L=[(i,R,None)for i,R in enumerate(cones())if rank(R)>=4 and (only==0 or rank(R)==only) and (part<0 or i//1876==part)]
        assert L
        print("initial",len(L),flush=True)
        for label,m,*args in phases:
            if m=='sweep':L=sweep(tmp,L,*args,first=label=='i')
            else:L=stage(tmp,L,m,*args)
            if label==last:break
        assert label==last
        end(L,T)
        ref=[(i,R,S)for j in range(4)for i,R,S in records(open(D/f'{last}{j}.out'))if rank(R)>=4 and (only==0 or rank(R)==only)and(part<0 or j==part)]
        print("matches saved output",L==ref,flush=True)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--audit',action='store_true')
    p.add_argument('--last',default=phases[-1][0])
    p.add_argument('--rank',type=int,default=0)
    p.add_argument('--part',type=int,default=-1)
    a=p.parse_args()
    if not __debug__:raise RuntimeError('enable assertions')
    if a.audit:audit(a.last)
    else:replay(a.last,a.rank,a.part)
