"""Small integer checks of the height estimates in effective.md and upper.md."""
from math import isqrt
if not __debug__:
    raise SystemExit('assertions required')
# Affine words and elimination of three spatial variables
s = 2**40
h = 100
d = 10
for _ in range(3):
    s = 8*s*s
    h = 2*h + 1
    d *= 2
assert s <= 2**400 and h <= 810 and d <= 80
print("elimination: count bit length", s.bit_length(), "height exponent", h, "degree", d)
assert 2*h+400 < 2100
D = 162
n = 13
L = n*(D-2)+1
m = (D-1)**n
# Numerator bound after differentiating, adding perturbation and reductions.
assert (D-2)*2**2100+1+D*2**(D-1) < 2**2120
H = m*(L*2120+1+m.bit_length())
print("monomials",m,"depth",L,"height exponent",H)
assert H<10**36
assert H+2*m+5<10**37
assert 11**11*10**132<10**146
assert 6**201<10**160 and 10500**33 < 10**140 and 625**8<10**23
print("coarse constants OK")
