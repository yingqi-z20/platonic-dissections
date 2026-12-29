"""Five rational intervals for the support-plane volume estimate."""
from fractions import Fraction as F
from math import isqrt
if not __debug__:
    raise SystemExit("run without -O")
def root(x):
    return F(isqrt(x.numerator*10**16//x.denominator),10**8)
def bound(t):
    c=root(3*(1-1/(8*t*t)))/2+root(F(1,2))/(4*t)
    assert c>F(95,100)
    return F(1733,1000)*t/(4*(c*c-F(1,4))*(c*t+F(1414,1000)))
assert 1414**2<2000000<1415**2 and 1733**2>3000000
assert (1+2*F(1414,3000))**3 > (5*F(54,100))**2
for i in range(10,15):
    x=F(i,10)
    y=min(F(i+1,10),F(1415,1000))
    a,b=[int(bound(t)*1000)+1 for t in (y,1/x)]
    print(x,y,a,b,a+b)
    assert a+b<540
