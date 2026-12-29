"""Exact sufficient tests on the ridge |x|+phi*z=phi^2 N."""
from itertools import groupby
from collections import Counter
import time

D = 10**15
r = 236067977499789
assert (2*D+r)**2 < 5*D**2 < (2*D+r+1)**2
EPS = D // 10**6
SAMPLES = (626,902,13,334,730,110,200,500,970,480)


def heights(j, m, x, y):
    # xi=j/100..(j+1)/100 ; a=m/1000 +-1/10^7
    # exact expressions are the minimum of two affine functions of xi
    c = min(-m*(D+r)-1000*r*(x+y), m*(r-D)+1000*(r*x + D*y))
    lo = (10*j*D + c - 1000*EPS) // (1000*D)
    hi = (10*(j+1)*D + c + 1000*EPS) // (1000*D)
    return lo % 7 if lo == hi else -1


def known(j, m, y):
    c = 10*j*D - 2*m*D - 1000*(2*D+r)*y
    h = c % (1000*D)
    return 470*D+1000*EPS < h and h+10*D+1000*EPS < 540*D


def run(line, ready):
    masks = [127] * 7
    # low seven bits = set of common residues. An unknown cell is usable only if ready.
    u = 0
    for i, v in enumerate(line):
        masks[i % 7] = 127 if ready[i] else (0 if v < 0 else 1 << v)
        if i >= 6:
            u = 127
            for a in masks:
                u &= a
            if u:
                return True
    return False


def test(j, m, stage):
    w, v = ((50,139) if stage == 1 else (28,82))
    rows, cols = range(-w,w+1), range(-v,v+1)
    table = [[heights(j,m,x,y) for x in cols] for y in rows]
    trans = list(zip(*table))
    a = [stage == 2 and known(j,m,y) for y in rows]
    b = [False] * len(cols)
    for t in range(1, len(rows)+len(cols)+3):
        last = sum(a)+sum(b)
        a = [u or run(line,b) for u,line in zip(a,table)]
        if any(v and sum(1 for _ in g) >= 7 for v,g in groupby(a)):
            return t
        b = [u or run(line,a) for u,line in zip(b,trans)]
        if last == sum(a)+sum(b):
            return None
    raise AssertionError


def main():
    assert __debug__
    for stage, rg in ((1, range(47,54)), (2, range(100))):
        wins = []
        for j in rg:
            for m in SAMPLES:
                t = test(j, m, stage)
                if t:
                    wins.append((m,t))
                    break
            else:
                raise AssertionError((stage,j))
        print('stage',stage,'intervals',len(wins),'iterations',dict(Counter(t for m,t in wins)))
        print('a samples x 1000',*(m for m,t in wins),flush=True)
    print('PASS: seven consecutive horizontal planes activated for all intervals')


if __name__ == '__main__':
    main()
