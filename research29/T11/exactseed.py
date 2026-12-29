"""Start a large computation with most of the exterior arcs already matched."""
from edgecheck import *
import contextlib,io
def fullseed():
    with contextlib.redirect_stdout(io.StringIO()):walls()
    for e in edges():
        print(e.i,e.j)
        for x in range(107):
            for y in range(107):
                for c in range(11):
                    r=['.']*3
                    for g,(d,t,a,b) in enumerate(D):
                        if e.selected(x,y,c,g):
                            assert r[a]=='.'
                            r[a]=chr(65+g)
                    assert r.count('.') in (0,3)
                    print(''.join(r),end='')
            print()
    print(''.join(''.join(sorted([chr(g+65) for g in w.BULK.get(c,())],key=lambda t:D[ord(t)-65][2])) or '...' for c in range(11)))
if __name__=='__main__':fullseed()
