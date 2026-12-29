"""Experiments for 56 and 70 placements."""
from pathlib import Path
from itertools import product, combinations, permutations
from collections import Counter,defaultdict
import sys
sys.path[:0]=[str(Path(__file__).resolve().parents[2])]
from check_d14 import *
from check_proper import U,ix
from verify import neg,zero,axes,roots,cyc,reflect

def act(g,w):
  if w in ix:return U[g[ix[w]]]
  return tuple(sum((U[g[ix[v]]][j]*u for u,v in zip(w,coords)),zero).half()for j in range(3))
coords=[tuple(Z(2*int(i==j))for i in range(3))for j in range(3)]
def key(v):return tuple((w.a,w.b)for w in v)
def undir(v):return min(v,neg(v),key=key)
def minus(g):return tuple(ix[neg(v)]for v in [U[i]for i in g])
F=G+[minus(g)for g in G]
V=sorted(set(map(undir,roots|axes)),key=key)
proj=[tuple(V.index(undir(act(g,t)))for t in V)for g in F]
def orbit(d):
 Y=defaultdict(list)
 for i,g in enumerate(F):Y[act(g,d)].append(i)
 return dict(Y)
def orbits(d):
 H=orbit(d)[d]
 print('stabilizer',H)
 print('orbits',set(tuple(sorted({proj[g][v]for g in H}))for v in range(15)))
if __name__=='__main__':
 for s in ((zero,q,p),A[0],coords[0]):orbits(s)
