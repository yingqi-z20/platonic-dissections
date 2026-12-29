from boards import *
from collections import Counter
def enumerate_bulk():
    l={(c,a):[(g,(c+dc)%11*8+b) for g,(d,dc,t,b) in enumerate(D) if t==a and (c+dc)%11<3] for c in w.BULK for a in range(3)}
    free=set(range(24))
    seq={}
    def rec():
        if not l:
            yield seq.copy()
            return
        key=min(l,key=lambda k:sum(j in free for g,j in l[k]))
        items=l.pop(key)
        for g,j in items:
            if j in free:
                free.remove(j);seq[key]=g
                yield from rec()
                free.add(j);del seq[key]
        l[key]=items
    yield from rec()
def flux(q):
    return tuple(sum(D[g][0][i] for g in q.values()) for i in range(4))
if __name__=='__main__':
    cc=Counter(map(flux,enumerate_bulk()))
    print(len(cc),sum(cc.values()))
    for i in range(4):print(i, sorted({x[i] for x in cc if x[i]%11==0}))
