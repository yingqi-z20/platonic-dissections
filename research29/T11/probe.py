from vacancies import *
from contextlib import redirect_stdout
import io
with redirect_stdout(io.StringIO()):
    cc=variants(1)
wall=Assess(1)
for (h,t),rs in cc.items():
    z=(0,h,(-2*h-t)%11,-h-(-2*h-t)%11)
    assert c(z)==t
    for r1,r2 in combinations(rs,2):
        xs={tuple(a+b for a,b in zip(z,r)) for r in (r1,r2)}
        assert all(map(wall.ty,xs)) and not wall.ty(z)
        loss=wall.assess2(xs|{z})
        print((h,t),r1,r2,[list(map(len,p)) for p in loss])
