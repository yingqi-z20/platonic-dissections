"""Test fixed placements on all three layers. Exploratory SAT, no elimination by itself."""
from itertools import permutations, combinations
from collections import defaultdict
from pysat.solvers import Solver
from math import comb
import sys
G=list(permutations(range(4)))
def D(n):
    return [(a,b,c,n-a-b-c) for a in range(n+1) for b in range(n-a+1) for c in range(n-a-b+1)]
def mul(p,q):return tuple(p[i] for i in q)
def formula(N,d,places):
    X=D(N);Y=D(N-d);T=defaultdict(list);edges=[]
    for y in Y:
        for g in G:
            edges.append((y,g))
            for w,p in places:
                x=tuple(w[i]+y[p.index(i)] for i in range(4))
                T[x,mul(p,g)].append(len(edges))
    for x in X:
        for s in G:
            z=T[x,s];yield z
            for a,b in combinations(z,2):yield [-a,-b]
def test(d,line):
    v=list(map(int,line.split()));assert len(v)==29
    W=D(d)
    P=sorted((W[i],G[p]) for i,p in zip(v[7::2],v[8::2]))
    print('extra',v[:7],'placements',' '.join(''.join(map(str,w))+'.'+''.join(map(str,p)) for w,p in P),flush=True)
    for n in [8,9,10]:
        with Solver(name='cd19',bootstrap_with=formula(n,d,P)) as sl:
            sl.conf_budget(25000)
            res=sl.solve_limited()
            print(n,res,sl.accum_stats()['conflicts'],flush=True)
if __name__=='__main__':
    for l in open(sys.argv[1]):test(int(sys.argv[2]) if len(sys.argv)>2 else 3,l)
