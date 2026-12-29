"""Formal scale checks for the virtual flag and E-step correction of D14/D28/I28.
Verifies the chosen relative paths; the proof deals with the continuum of translates.
"""
from collections import Counter
from itertools import product,permutations
from check_d14 import N,Z,p,q,a,zero,one,A,E
from check import data
from check_bars import det,flat
from verify import sub

def vec(c,U):
    c=[w if isinstance(w,Z)else Z(w)for w in c]
    return tuple(sum((w*u for w,u in zip(c,r)),zero)for r in zip(*U))

def formal_flag(name,order):
    # Entries are the flag vertices scaled by N/7, expressed in A coordinates.
    assert N%420==0
    c=Z(N//7)
    O=(zero,)*3
    vertices=(O,
              ((p+Z(2))*Z(N//35)if name=='D'else c,zero,zero),
              (c.half(),c.half(),zero),
              ((q*q*c if name=='D'else Z(N//21)),)*3)
    for i,v in enumerate(vertices[1:],1):
        assert all(v[k]==v[0]for k in range(i)) and not any(x!=zero for x in v[i:])
        if name=='D':
            assert sum(v,zero)+(a-one)*v[0]==p*c
        else:assert sum(v,zero)==c
    dirs=[A[i]for i in order]
    physical=[vec(v,dirs)for v in vertices]
    assert all(not w.a%2 and not w.b%2 for u in physical for w in u)
    return physical

def paths(name,order):
    U=formal_flag(name,order)
    axes=A+E
    M=[flat(v)for v in axes]
    denom=det(M)
    assert denom
    def coords(u):
        c=[]
        for i in range(6):
            s=det(M[:i]+[flat(u)]+M[i+1:])
            assert s%denom==0
            c.append(s//denom)
        assert vec(c,axes)==u
        return c
    results=[]
    for t,n in [(1,84),(2,56),(3,35)]:
        words=[k for k in product(range(7),repeat=4)if sum(k)==7-t]
        assert len(words)==n
        for idx in range(0,n,7):
            group=words[idx:idx+7]
            assert len(group)==7
            anchor=vec(group[0],U)
            target=Counter()
            signed=Counter()
            for k in group:
                u=sub(vec(k,U),anchor)
                r=coords(u)
                # Phase = E coordinates, by rational independence modulo the A lattice.
                end=tuple(r[3:])
                target[end]+=1
                if k==group[0]:continue
                w=(0,0,0)
                for j,l in enumerate(end):
                    nxt=tuple(x+l*int(i==j)for i,x in enumerate(w))
                    signed[w]-=1
                    signed[nxt]+=1
                    w=nxt
                assert w==end
                results.append(end)
            assert all((signed[t]-target[t])%7==0 for t in signed.keys()|target.keys())
    assert len(results)==150
    print(name,order,': 25 septuples,',len(results),'paths,',len(set(results)),
          'different net displacements, maximum length',max(sum(map(abs,t))for t in results))

def corners():
    box=set(product(range(2),repeat=3))
    shapes={frozenset(map(tuple,S))for S,H in data('seven')[1]}
    for x,y in permutations(box,2):
        assert box-{x}in shapes
        diff=Counter(box-{x})
        diff.subtract(box-{y})
        assert diff==Counter({y:1,x:-1})
        # Offsets in A coordinates, including the integer part.
        dx=[Z(i)-q*Z(sum(x)-i)for i in x]
        dy=[Z(i)-q*Z(sum(y)-i)for i in y]
        assert all((t+Z(2)*q).sign()>=0 and (one-t).sign()>=0 for t in dx)
        assert vec(dx,A)==vec(x,E)
        b=[(s-t).b for s,t in zip(dx,dy)]
        assert max(map(abs,b))in (1,2)
        assert any(all(((Z(0,c)-Z(j))*(Z(0,c)-Z(j))*Z(25)-one).sign()>0
                       for j in range(-4,5))for c in b)
    assert (Z(9)-one-Z(2)*q-Z(6)).sign()>0
    print('All 56 ordered E-corner differences, offsets and 5-bin separation passed.')

def main():
    if not __debug__:raise SystemExit('Run without -O')
    corners()
    for name,perm in [('D',(0,1,2)),('D',(0,2,1)),('I',(0,1,2))]:
        paths(name,perm)

if __name__=='__main__':main()
