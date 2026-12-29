"""All cells of the cap arrangement. Comparisons in Q(phi), including feasibility."""
from functools import cmp_to_key
from itertools import product
from check_paths import Z, E, O, p, q, S

K=9
W=42

def floor_p(n):
    # floor(n phi) for nonnegative integers
    from math import isqrt
    return (n+isqrt(5*n*n))//2

def roof(l):
    return W-floor_p(l+K)

def borders(length):
    assert length in (3,5)
    return (O,S*S) if length==5 else (S*S,S*q)

def boxes(length):
    lo,hi=borders(length)
    return ((-q*hi,E-q*lo), (-E+S*lo,q+S*hi), (q*lo,E+q*hi), (-E+p*lo,q+p*hi))

def candidates(length):
    """Output all candidate integer labels and their four lower bounds."""
    box=boxes(length)
    for i in range(35):
        qi=q*Z(i)
        for l in range(length):
            u=l-max(0,i-K)
            for k in range(-120,roof(l)+1):
                C=Z(k,u)
                # j=0 gives the constant part. y,D increase, z,E decrease with j.
                aa=q*C
                bb=-qi-S*C
                dd=-aa
                ee=-qi-p*C
                for j in range(61):
                    if (Z(j)-p*Z(i+1)).sign()>=0:
                        break
                    b=bb+Z(j)
                    if (b-box[1][1]).sign()>=0:
                        break
                    en=ee+Z(j)
                    if (en-box[3][1]).sign()>=0:
                        break
                    a=aa-Z(j)
                    if (a-box[0][1]).sign()>=0:
                        continue
                    d=dd-Z(j)
                    if (d-box[2][1]).sign()>=0:
                        continue
                    yield (i,l,j,k),(a,b,d,en)

def make_grid(length):
    box=boxes(length)
    pts=dict(candidates(length))
    cuts=[set((x,y)) for x,y in box]
    for v in pts.values():
        for k,x in enumerate(v):
            if (x-box[k][0]).sign()>0:
                cuts[k].add(x)
    cuts=[sorted(t,key=cmp_to_key(lambda u,v:(u-v).sign())) for t in cuts]
    indices=[{v:i for i,v in enumerate(c)} for c in cuts]
    rank={k:tuple(m.get(a,0) for a,m in zip(v,indices)) for k,v in pts.items()}
    return cuts,rank

# An endpoint is a fraction (a,b), b>0. Coefficients of t in affine bounds
# are doubled, so all constants in the intersection test are in Z[phi].
def lt(x,y):
    return (x[0]*y[1]-x[1]*y[0]).sign()<0

def restrict(state,lows,highs):
    """Intersect a t-interval with every lower<upper comparison."""
    left,right=state
    for x,a in lows:
        for y,b in highs:
            v=a-b
            s=v.sign()
            if s==0:
                if (y-x).sign()<=0:
                    return None
            elif s>0:
                z=(Z(2)*(y-x),v)
                if lt(z,right):
                    right=z
            else:
                z=(Z(2)*(x-y),-v)
                if lt(left,z):
                    left=z
    if lt(left,right):
        return left,right
    return None

def cells(length,cuts):
    c0,c1=borders(length)
    t0,t1=Z(2)*q*c0,Z(2)*q*c1
    m=Z(-2)
    def pairs(u,v,full):
        for i,(x,y) in enumerate(zip(u,u[1:])):
            for j,(z,h) in enumerate(zip(v,v[1:])):
                if (y+t1-z).sign()<=0 or (x+t0-h).sign()>=0:
                    continue
                lows,highs=[(x,O),(z,m)],[(y,O),(h,m)]
                if full:
                    lows.append((O,-E))
                    highs.append((E,-E))
                iv=restrict(((t0,E),(t1,E)),lows,highs)
                if iv:
                    yield i,j,lows,highs,iv
    B=list(pairs(cuts[1],cuts[3],False))
    for i,h,u,v,(a,b) in pairs(cuts[0],cuts[2],True):
        for j,k,y,z,(l,r) in B:
            lo=l if lt(a,l) else a
            hi=r if lt(r,b) else b
            if not lt(lo,hi):
                continue
            added=lambda u,y:[(a+c,b+d) for (a,b),(c,d) in product(u,y)]
            state=restrict((lo,hi),added(u,y),[(q,-S)])
            if state and restrict(state,[(O,-S)],added(v,z)):
                yield (i,j,h,k)

def profile(length):
    cuts,rank=make_grid(length)
    return rank,list(cells(length,cuts))

if __name__=='__main__':
    for length in (3,5):
        cuts,rank=make_grid(length)
        ids=list(cells(length,cuts))
        print(length,[len(x)-2 for x in cuts],len(rank),len(ids),flush=True)
