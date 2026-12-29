"""Local matching under the exclusion of q0<q2 and q1<q3.
Coordinates are pairs of numerators at the two interval endpoints.
"""
from collections import defaultdict
from itertools import permutations,combinations,product
from functools import lru_cache
from fractions import Fraction

class Test:
    def __init__(self,lo,hi,bound=None,maxn=None):
        a,b=Fraction(lo),Fraction(hi)
        assert 0<=a<=b<=1 and b>0 and a<1
        self.lo,self.hi=a,b
        self.s=a.denominator,b.denominator
        self.t=a.numerator,b.numerator
        self.n=self.coord(17,2)
        if bound is not None:
            assert a==b and bound>=self.n[0]
            self.n=(bound,bound)
        self.maxn=maxn
        assert maxn is None or a==b and maxn>=self.n[0]
        self.moves=[]
        for i,k,p,l in permutations(range(4)):
            # The tuple (i,k,p,l) differs from (i,l,k,p) by a 3-cycle.
            pair=next(y for x,y in ((i,k),(k,i),(p,l),(l,p)) if x==0)-1
            odd=sum(x>y for x,y in combinations((i,k,p,l),2))%2
            d=tuple(self.coord(1-4*(j==i),(j==p)-(j==i)) for j in range(1,4))
            self.moves.append((d,pair,2*l+odd,(i,k,p,l)))
    def coord(self,a,b):return tuple(a*s+b*t for s,t in zip(self.s,self.t))
    @staticmethod
    def lt(a,b):return a[0]<=b[0] and a[1]<=b[1] and a!=b
    @staticmethod
    def shift(x,d,h):return tuple((a+h*c,b+h*e) for (a,b),(c,e) in zip(x,d))
    def valid(self,x):
        return all(a>=0 and b>=0 for a,b in x) and self.lt(tuple(map(sum,zip(*x))),self.n)
    def formula(self,P):
        P=sorted(set(P))
        assert P and all(self.valid(x) for x in P)
        lt=self.lt
        def ok(x,floor):
            if self.maxn is not None and sum(v[0] for v in x)+floor[0]>=self.maxn:return False
            return all(not lt(u,floor) for u in x)
        @lru_cache(None)
        def signmask(x):
            n0=(self.n[0]-sum(a for a,b in x),self.n[1]-sum(b for a,b in x))
            def below(i,k):
                if i==0:
                    return self.maxn is not None and k!=0 and sum(v[0] for v in x)+x[k-1][0]>=self.maxn
                if k==0:return lt(x[i-1],n0)
                return lt(x[i-1],x[k-1]) or (x[i-1]==x[k-1] and i<k)
            return tuple(tuple(below(i,j) for j in range(4)) for i in range(4))
        def permitted(x,g):
            i,k,p,l=g
            m=signmask(x)
            return not (m[i][k] and m[l][p])
        Y={x for x in P if ok(x,self.s)}
        for x in P:
            for d,a,b,g in self.moves:
                if not permitted(x,g):continue
                y=self.shift(x,d,1)
                if ok(y,self.s):Y.add(y)
        B={x:i+1 for i,x in enumerate(sorted(Y))}
        top=len(B);A=defaultdict(list);cls=[]
        def mutex(row):
            for a,b in combinations(row,2):cls.append([-a,-b])
        for y,j in B.items():
            rows=[[-j] for b in range(8)]
            for d,a,b,g in self.moves:
                x=self.shift(y,d,-1)
                if not ok(x,(0,0)) or not permitted(x,g):continue
                top+=1;A[x,a].append(top);rows[b].append(top)
                if x in B:cls.append([-top,-B[x]])
            for row in rows:cls.append(row);mutex(row)
        for row in A.values():mutex(row)
        for x in P:
            for a in range(3):cls.append(A[x,a]+([B[x]] if x in B else []))
        return top,cls,len(B)

def read_points(file):
    rows=file.read_text().splitlines()
    lo,hi,*bounds=rows[0].split()
    t=Test(lo,hi,*map(int,bounds))
    P=[]
    for line in rows[1:]:
        a,b,c,d,e,f=map(int,line.split())
        P.append(((a,b),(c,d),(e,f)))
    assert len(set(P))==len(P)
    return t,sorted(P)
