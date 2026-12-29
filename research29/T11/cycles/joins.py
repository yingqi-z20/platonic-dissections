from edge import *
if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions on')
    T,H=walls(tag='r')
    _,old=walls()
    changed=0
    for i,h in enumerate(H):
        assert h.sign==old[i].sign
        changed+=sum(len(s-old[i].rows[u]) for u,s in h.rows.items())
    print('changed',changed)
    assert changed==35
    for i,j in combinations(range(4),2):
        e=Edge(T,H,i,j,43)
        f=[e.deficit(u) for u in range(e.g)]
        used=set()
        for l,q in enumerate((12,24,24),1):
            assert 11*T.w[e.k]%e.g==0
            u=(q-l*T.w[e.k])%e.g
            assert f[u]%11==0 and 0<f[u]//11<e.cells
            used.add(u)
        print('pair',i,j,e.g,[v%11 for v in f],sorted(used))
