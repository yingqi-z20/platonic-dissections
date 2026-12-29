from bulk import *
def allmatch(p,b):
    gr=graph(p,b)
    src={11*c+k for c in range(11) if c not in b for k in range(3)}
    seq=[];free=set()
    def rec():
        if not src:
            yield tuple(seq)
            return
        x=min(src,key=lambda v:sum(y not in free for y,j in gr[v]))
        src.remove(x)
        for y,j in gr[x]:
            if y not in free:
                free.add(y);seq.append((x//11,j));yield from rec()
                seq.pop();free.remove(y)
        src.add(x)
    yield from rec()
def flux(q):return tuple(sum(D[j][0][i] for c,j in q) for i in range(4))
if __name__=='__main__':
    for p,b in candidates(True):
        if not test(p,b):continue
        losses=Counter(map(flux,allmatch(p,b)))
        print('tot',sum(losses.values()),'zero',losses[(0,0,0,0)],'minimum norm^2',min(sum(y*y for y in x) for x in losses))
        for q in allmatch(p,b):
            if not any(flux(q)):print('zero example',sorted(q));break
