"""Finite grid cases for the D14 construction. Quadratic arithmetic only."""
from dataclasses import dataclass
from itertools import product
from functools import total_ordering, lru_cache

@total_ordering
@dataclass(frozen=True)
class F:
    """(a + b*sqrt(5))/100."""
    a: int
    b: int = 0
    def __add__(self,other):
        return F(self.a+other.a,self.b+other.b)
    def __sub__(self,other):
        return F(self.a-other.a,self.b-other.b)
    def __mul__(self,k):
        return F(self.a*k,self.b*k)
    def __lt__(self,other):
        a,b=self.a-other.a,self.b-other.b
        if b==0:return a<0
        if b>0:return a<0 and a*a>5*b*b
        return a<=0 or a*a<5*b*b

@lru_cache(None)
def num(n):
    return F(100*n)

alpha=F(0,100)
delta=alpha-num(1)
rho=alpha+num(2)
tau=alpha+num(1)
low=F(1425)
cut=F(1625)
top=alpha*12
inner=alpha*10
caplo=F(1650)-rho
caphi=F(1660)
width=delta*3

# An index 2*y + z denotes (0,y,z), y=0,...,5 and z=0,1.
ports=(('+',),('+B','+4'),('+8A','+49','+17','+68'),
       ('+38A','+46B','+467','+168','+457','+456'),
       ('-38A','-08A','+018A','+0123'),('-8A','-0A'),('-A','-0','-2'))
allports=tuple(s for row in ports for s in row)
early=tuple(s for s in allports if s not in ('-38A','-08A'))
cube=((0,0,0),(0,0,1),(0,1,0),(0,1,1),(1,0,0),(1,0,1))
Z=[frozenset(cube[:t])for t in range(7)]
Z[1]=frozenset({cube[1]})
Z[3]=frozenset({cube[0],cube[1],cube[5]})

def patch(t):
    return {(x+2,y+2,z) for x,y,z in Z[t]}

def arms(u,v,t):
    return frozenset(product(range(u),range(2),range(2)))|frozenset(product(range(2),range(v),range(2)))|patch(t)

def cyclic(S,j):
    return frozenset(v[j:]+v[:j]for v in S)

def port(s):
    assert s in allports
    return {(int(c,16)//2,int(c,16)%2)for c in s[1:]}

def expand(V,inc,out):
    """Compute required point set after both handoffs."""
    V=set(V)
    C={(y,z,2 if inc[0]=='+' else 1)for y,z in port(inc)}
    if inc[0]=='+':
        assert V.isdisjoint(C)
        V.update(C)
    else:
        assert C<=V
        V.difference_update(C)
    C={(0 if out[0]=='+' else -1,y,z)for y,z in port(out)}
    if out[0]=='+':
        assert C<=V
        V.difference_update(C)
    else:
        assert V.isdisjoint(C)
        V.update(C)
    assert len(V)%7==0
    return V

def span(U):
    m=1
    while alpha*m<U:m+=1
    return range(m)

def bins(L,U,volume):
    levels={L,U}
    for m in span(U):
        for j in range(2*m+1 if volume else m+4):
            t=alpha*m+num(j)
            if L<t<U:levels.add(t)
    h=sorted(levels)
    return list(zip(h,h[1:]))

def cap_cases():
    """Representative up to cyclic permutation. Each resulting set is sorted."""
    I=bins(caplo,caphi,True)
    pts=[(p,alpha*max(p)+num(sum(p)-max(p)),[i for i in range(3)if p[i]==max(p)])
          for p in product(span(caphi),repeat=3)]
    sets=set()
    for J in product(I,repeat=3):
        if max(a for a,b in J)-min(b for a,b in J)>=delta:continue
        if J>min(J[1:]+J[:1],J[2:]+J[:2]):continue
        pts0=tuple(p for p,t,ids in pts if all(t<=J[i][0]for i in ids))
        sets.add(pts0)
    return [frozenset(S)for S in sorted(sets,key=lambda s:(len(s),s))]

def slab_cases(L,U):
    """Cover min(A,B) in (L,U) and |A-B|<3*(sqrt(5)-1)."""
    I=bins(L,U+width,False)
    pts=[((x,y,z),alpha*x+num(y+z),alpha*y+num(x+z))
         for x,y,z in product(span(U+width),span(U+width),range(2))]
    sets=set()
    for (a,b),(c,d)in product(I,repeat=2):
        if min(a,c)>=U or max(a-d,c-b)>=width:continue
        # For y-x>=3 the y constraint implies the x constraint
        # and conversely. The inactive level may vary within a bin.
        pts0=tuple(v for v,s,t in pts if (v[1]-v[0]>=3 or s<=a)
                                       and(v[0]-v[1]>=3 or t<=c))
        sets.add(pts0)
    return [frozenset(S)for S in sorted(sets,key=lambda s:(len(s),s))]

def cases(group):
    if group=='cap':
        for i,V in enumerate(cap_cases()):yield i,V,('+',),early
    elif group=='center':
        for i,V in enumerate(slab_cases(inner-tau*2,inner)):
            assert Z[len(V)%7]<=V
            yield i,V-Z[len(V)%7],('+',),('+',)
    elif group in ('start','slab'):
        L,U=(low,cut)if group=='start'else(cut,top)
        for i,V in enumerate(slab_cases(L,U)):
            yield i,V,early if group=='start'else allports,allports
    elif group=='arms':
        for i,(u,v,t) in enumerate(product(range(6,13),range(6,13),range(7))):
            yield i,arms(u,v,t),allports,allports
    else:
        raise ValueError(group)

groups=('cap','start','slab','center','arms')
if __name__=='__main__':
    for g in groups:
        C=list(cases(g))
        print(g,len(C),min(len(V)for i,V,a,b in C),max(len(V)for i,V,a,b in C),sum(len(a)for i,V,a,b in C))
