from permuteI import *
from itertools import combinations
def family():
 V={v for v in product(range(13),repeat=3)if sum(v)<13}
 def regions():
    for axis,perm in enumerate(((0,1,2),(1,2,0),(2,0,1))):
        for x in range(6):
            for y in range(6-x):
                z=5-x-y
                def choose(name,t):
                    U={v for v in V if v[perm[0]]>=x and 0<=v[perm[1]]-y<t[0] and 0<=v[perm[2]]-z<t[1]}
                    return (name,axis,x,y,z),U
                yield choose('C8',(2,2))
                yield choose('R8',(2,7))
                if z>0:
                    z-=1
                    yield choose('R9',(2,7))
                    yield choose('W9',(9,7))
                if z>0:
                    z-=1
                    yield choose('W10',(10,7))
 A=list(regions())
 # Try to cover one or more vertices with known small diagrams.
 seen=set()
 for key,S in A:
    if key[1] or not any(max(v)==12 for v in S):continue
    for k,T in A:
        if S&T:continue
        R=V-(S|T)
        if R in seen:continue
        seen.add(frozenset(R))
        yield [key,k],R
def test(rev=False):
 table=include(rev)
 with ex.Solver()as sl:
    for pos,(keys,W)in enumerate(sorted(family(),key=lambda u:len(u[1]))):
        z=sl.solve(W,900)
        if z:
            print('found',len(W),keys,len(z),sl.nodes,rev,flush=True)
            save(z,table,'13split')
            return True
        if pos%200==0:print('try',pos,len(W),sl.nodes,flush=True)
if __name__=='__main__':test(False)or test(True)
