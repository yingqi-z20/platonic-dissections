"""D70 rotations: straight 7-rods and two 98-point closed configurations."""
from pathlib import Path
import sys
from collections import Counter,defaultdict
from itertools import product

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT / "smallgold"))
from check50 import G,J,K,H,W,C,E,L,O,WORDS,S,basis,step,mul,products,direction
from check50 import DD,coord,labels


def placements(cells,atoms):
    tab = defaultdict(Counter)
    assert len(set(atoms))==len(atoms)
    assert len(set(cells))==len(cells)
    for z,g in atoms:
        tab[z].update(mul(h,g) for h in J)
        for i in [1,2,3]:
            tab[step(z,g,i)].update(mul(h,g) for h in K)
    assert tab == {z:Counter(G) for z in cells}


def ring(word):
    z,h = O,W[0]
    cells,atoms = [],[]
    for j,c in enumerate(word):
        e = int(word[j-1])
        a = W[1] if e==0 else L[0]
        tags = (C-{E}) | {L[e]} | products(C,[a])
        assert len(tags)==6
        atoms.extend((z,s) for s in products(tags,[h]))
        cells.append(z)
        for i in range(1,4):
            cells.extend([step(z,h,i),step(z,mul(a,h),i)])
        z = step(z,h,4)
        h = mul(L[int(c)],mul(W[1],h))
    assert (z,h)==(O,W[0]) and len(cells)==98
    placements(cells,atoms)
    assert len({u[:2]+u[3:] for u in cells})==98
    return cells


def count(loops):
    t = [0]*(len(loops)+1)
    for b in product(range(1,7),repeat=5):
        x = b[:2]+(1,)+b[2:]
        def v(s):
            return sum(i*j for i,j in zip(x,s))%7
        if all(v(a) for a in S.values()):
            t[0]+=1
            for j,l in enumerate(loops,1):
                if Counter(map(v,l))!={a:len(l)//7 for a in range(7)}:
                    break
                t[j]+=1
    return t


if __name__=='__main__':
    labels()
    for g in G:
        placements([step(O,g,i) for i in range(-3,4)],[(O,h) for h in products(H,[g])])
    print('all straight 7-rods checked')
    loops=[ring(w) for w in WORDS]
    print('98-point loops, one point per vertical, checked',len(loops))
    t=count(loops)
    assert t==[4296,4,0]
    print('survivors',t)
