from itertools import permutations,product
from collections import Counter,defaultdict
def e(j,s):return tuple(s*int(j==i)for i in range(3))
def add(x,y):
 return tuple(a+b for a,b in zip(x,y))
def sub(x,y):return tuple(a-b for a,b in zip(x,y))
def shape(x,y,z,s,t,w,v):
 d=e(x,s);a=e(y,t);r=e(z,w);r1=e(z,v)
 return frozenset([(0,0,0),d,a,add(d,a),r,add(d,r1)]),a
def cores():
 for p in permutations(range(3)):
    for signs in product([1,-1],repeat=4):
       S,h=shape(*p,*signs)
       yield frozenset(sub(v,h)for v in S)
C=set(cores())
def normalize(V):
 r=tuple(map(min,zip(*V)))
 return tuple(sorted(sub(t,r)for t in V))
def pairs():
 for X in C:
    for T in C:
        for y in {sub(x,t)for x in X for t in T}-X:
            Z0={add(t,y)for t in T}
            if (0,0,0)not in Z0 and X|{y}==Z0|{(0,0,0)}:
                yield X|Z0,X,Z0
if __name__=='__main__':
 print(len(C))
 P={normalize(v)for v,w,t in pairs()}
 print(len(P),Counter(tuple(sorted(map(max,zip(*V))))for V in P));print(sorted(P)[:8])
