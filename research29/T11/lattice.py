from bulkgraph import *
from math import gcd
def det(x,y,z):
    return sum(x[i]*(y[(i+1)%3]*z[(i+2)%3]-y[(i+2)%3]*z[(i+1)%3]) for i in range(3))
def assess(S):
    d=sorted({z for c,z in cycles(S)})
    H=gcd(*(det(a,b,c) for a,b,c in itertools.combinations(d,3)))
    guards=[]
    for x,y in itertools.permutations(d,2):
        vals=[det(x,y,z) for z in d]
        if min(vals)<0 or max(vals)==0:continue
        t=tuple(det(x,y,[int(i==j) for i in range(4)]) for j in range(4))
        guards.append(tuple(v//gcd(*t) for v in t))
    return H, sorted(set(guards))
if __name__=='__main__':
    for s in parts[:2]:
        print(assess(s))
