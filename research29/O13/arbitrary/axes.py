"""Necessary incidence matrices at vertices for two arbitrary preimage centres."""
from itertools import product, combinations, combinations_with_replacement
from math import gcd


def dot(x,y):
    return sum(a*b for a,b in zip(x,y))

def sub(x,y):
    return tuple(a-b for a,b in zip(x,y))

def cross(x,y):
    return tuple(x[i]*y[j]-x[j]*y[i] for i,j in [(1,2),(2,0),(0,1)])

def axes(b,n):
    # n in decreasing order. Opposite pairs may be swapped and permuted.
    U=[x for x in product(range(min(8,b)+1),repeat=3) if sum(x)<=b and dot(x,n)==8]
    V=[]
    for x,y in combinations_with_replacement(U,2):
        if sum(x)+sum(y)==b:
            V.append((x,y,tuple(u+v for u,v in zip(x,y))))
    ix={z:[] for x,y,z in V}
    for i,(x,y,z)in enumerate(V):ix[z].append(i)
    for i,j in combinations_with_replacement(range(len(V)),2):
        x,y,z=V[i]
        u,v,w=V[j]
        for k in ix.get(tuple(b-c-d for c,d in zip(z,w)),()):
            if k<j:continue
            r,s,_=V[k]
            yield x,y,u,v,r,s

ones=(1,1,1)
def candidates(C,a,b):
    for x in C:
        if any(cross(ones,x)):break
    else:return
    y=next((v for v in C if dot(v,cross(ones,x))),None)
    rank3=y is not None
    if not rank3:y=cross(ones,x)
    den=b*dot(ones,cross(x,y))
    assert den
    for k in range(a+1):
        for h in range(a+1-k if rank3 else 1):
            u=tuple(a*d+b*(k*e+h*f)for d,e,f in zip(cross(x,y),cross(y,ones),cross(ones,x)))
            w=[]
            for v in C:
                t,r=divmod(dot(u,v),den)
                if r or t<0 or t>a:break
                w.append(t)
            if len(w)==6:
                assert sum(w)==a
                yield tuple(w)
