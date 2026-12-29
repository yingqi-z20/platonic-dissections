from middle import *
from math import gcd
from fractions import Fraction
def gap(W):
    return [min(Fraction(r[i],sum(r))for r in W)for i in range(len(W[0]))]
def ratio(W,i,j):
    return min(Fraction(r[i],r[j])for r in W if r[j])
def scan(W):
    n=len(W[0])
    return sum(gap(W)),sum(1 for i in range(n)for j in range(n)if i!=j and ratio(W,i,j)>0)
if __name__=='__main__':
    L=audit21()
    for i,R,S,W in L:
        m,n=scan(W);print(i,len(W),round(float(m),3),n)

def reducepair(R,W,cap=55,loops=12):
    n=len(R)
    R=R[:];W=W[:]
    def size(r):return -r[3]-r[6]
    def simplify(r):
        g=gcd(*r)
        return tuple(z//g for z in r)
    for level in range(loops):
        options=[]
        for i in range(n):
            for j in range(n):
                if i==j:continue
                bound=ratio(W,i,j)
                for q in range(1,5):
                    p=(q*bound.numerator-1)//bound.denominator
                    if p<1:continue
                    p=min(p,(cap*q)//max(1,max(map(abs,R[i]))))
                    while p>0:
                        r=tuple(q*x+p*y for x,y in zip(R[j],R[i]))
                        g=gcd(*r)
                        if max(map(abs,r))<=cap*g:break
                        p-=1
                    if p<=0:continue
                    v=Fraction(p*size(R[i]),q*size(R[j]))
                    options.append((v*Fraction(1,q),-q,p,i,j,g,simplify(r)))
        if not options:break
        v,z,p,i,j,g,r=max(options)
        if v<Fraction(1,12):break
        q=-z
        R[j]=r
        def change(w):
            v=[t*q for t in w]
            v[i]-=p*w[j];v[j]=g*w[j]
            assert min(v)>=0 and max(v)>0
            return simplify(v)
        W=[change(w)for w in W]
    return R,W
