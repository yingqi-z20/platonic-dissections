"""Rational enclosure of the two cost functions for a nearly common image."""
from fractions import Fraction as F
from math import isqrt
if not __debug__:
    raise SystemExit("run without -O")
scale=10**12
def lo(x):
    assert x>=0
    return F(isqrt(x.numerator*scale**2//x.denominator),scale)
def hi(x):
    return lo(x)+F(1,scale)

def upper(t):
    r=t/(lo(1+t*t))
    k=r+F(12,10000)
    assert k<F(87,100)
    l=k/lo(1-k*k)
    ray=l*l/((l+lo(F(3)))*(l+lo(F(1,3))))
    face=F(0)
    if 2*l*l>=1:
        c=lo(3*(1-1/(8*l*l)))/2+lo(F(1,2))/(4*l)
        assert c>F(9,10)
        face=hi(F(3))*l/(4*(c*c-F(1,4))*(c*l+lo(F(2))))
    return F(1008,1000)*max(ray,face)

assert (1+F(1201,1000000)/F(498,1000))**3<F(1008,1000)
best=F(1)
for i in range(1000,1733):
    r=F(i,1000)
    s=F(i+1,1000)
    cost=upper(s)+upper(1/r)
    target=(1+s)**3/(5*hi(1+s*s)**3)*(1-F(1,10**18))**3
    best=min(best,target-cost)
assert best>F(2,1000)
print('intervals',733,'slack x10^6 floor',int(best*10**6))
