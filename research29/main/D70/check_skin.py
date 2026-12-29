"""Exact support gap checks for all 24 orientations; no floating point."""
from collections import Counter
from functools import cmp_to_key
from rings import WORDS,basis,ring
from check50 import Z,p,q,zero,one,dot,cyc

r=q*q*q
assert (Z(4)*r-one).sign()<0<(Z(5)*r-one).sign()


def check(word):
    M=[]
    for x in ring(word):
        M.append(tuple(sum((Z(a)*v[i] for a,v in zip(x,basis)),zero)
                       for i in range(3)))
    stats=Counter()
    for i in range(3):
        for e in (1,-1):
            for f in (1,-1):
                n=cyc((Z(e),zero,p*Z(f)),i)
                vec=[dot(n,v)*q*q for v in M]
                H=max(vec,key=cmp_to_key(lambda a,b:(a-b).sign()))
                depths=Counter(H-x for x in vec)
                assert sum(c for h,c in depths.items() if (h-r).sign()<0)==1
                if depths[one]:
                    stats["one"]+=1
                else:
                    assert depths[Z(4)*r] and depths[Z(5)*r]
                    stats["both"]+=1
    print(word,'depth 1 available',stats["one"],'use 4r and 5r',stats["both"])
    return stats


if __name__=="__main__":
    a,b=map(check,WORDS)
    assert a=={"one":12} and b=={"one":11,"both":1}
