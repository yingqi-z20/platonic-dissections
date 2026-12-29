from gaps import *
from itertools import product
from functools import cache
@cache
def labelsets(m,U):
 assert len(U) in (1,2)
 A=[key(U,0,j) for j in range(m)]
 if len(U)==2:
    # check rank of the parametric directions over Z/13.
    assert any((a*d-b*c)%13 for (a,b),(c,d)in combinations(A,2))
 W=set()
 for x in product(range(13),repeat=len(U)):
    if not any(x):continue
    W.add(tuple(sum(a*b for a,b in zip(y,x))%13 for y in A))
 return W
def normalized(v):
 s=next((x for x in v if x),0)
 if not s:return None
 return tuple(x*pow(s,-1,13)%13 for x in v)
def choices(m,U,extra):
 # Labels modulo 13, up to translation and nonzero scale
 V=set()
 for B in labelsets(m,U)|{(0,)*m}:
    A=normalized(B)
    if A is None:
       for x in product(range(13),repeat=extra):
           y=normalized(B+x)
           if y:V.add(y)
    elif B==A:
       for x in product(range(13),repeat=extra):V.add(A+x)
 return V
def allpartners(m,U,extra):
 P={}
 for i,j in combinations(range(m+extra),2):
    w=key(U,i,j)if j<m else(-1,i,j)
    P.setdefault(w,[]).append((i,j))
 return list(P.values())
def viable(m,U,extra):
 W=allpartners(m,U,extra)
 for T in choices(m,U,extra):
    if sum(n*n//4 for n in Counter(T).values())>=13:yield 0,T
    freq=Counter()
    for L in W:
        i,j=L[0]
        a=abs(T[i]-T[j])
        freq[min(a,13-a)]+=1
    for d,n in freq.items():
        if d and n>=13:yield d,T
if __name__=='__main__':
 W=Counter();V={}
 for m,b,U in read():
    e=1+(11-2*m+b.bit_count())//2
    if m+e<8:continue
    for d,t in viable(m,U,e):
       W[m,len(U),e,bool(d)]+=1
       V[m,len(U),e,bool(d)]=(m,b,U,d,t)
 print(W,V)
