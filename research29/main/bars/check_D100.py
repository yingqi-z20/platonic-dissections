"""Expand all 100 images of the generators of the two rings and each straight rod."""
from pathlib import Path
from collections import Counter,defaultdict
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'smallgold'))
import check50 as d

def check():
    d.labels()
    u=d.perm(d.neg)
    double=lambda x:x | d.products([u],x)
    G,A,B=map(double,(d.G,d.J,d.K))
    assert len(G)==120 and len(A)==20 and len(B)==40
    sizes=Counter()
    def positions(tiles,atoms):
        assert len(set(atoms))==len(atoms)
        assert len(set(tiles))==len(tiles)
        count=defaultdict(Counter)
        for v,h in atoms:
            count[v].update(d.mul(g,h) for g in A)
            for n in (1,2):
                count[d.step(v,h,n)].update(d.mul(g,h) for g in B)
        assert count=={v:Counter(G) for v in tiles}
        sizes[len(tiles)]+=1
    orig=d.check_positions
    try:
        d.check_positions=positions
        for h in d.G:
            d.bar(h)
        for word in d.WORDS:
            d.ring(word)
    finally:
        d.check_positions=orig
    assert sizes=={5:60,70:2}
    print('D100: 50 proper and 50 reversing placements. 60 rod labelings and two 70-point rings:',
          sum(k*v*120 for k,v in sizes.items()),'labels passed.')

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Do not disable assertions')
    check()
