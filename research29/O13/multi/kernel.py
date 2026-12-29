from pathlib import Path
from subprocess import run
D=Path(__file__).resolve().parent
def create(where):
    t=(D.parent/'finite'/'board.hpp').read_text()
    t=t.replace('#include "../certificate/probe.hpp"','#include "probe.hpp"\nconstexpr int M=13;\nusing Placements=vector<V>;\nusing Angular=vector<const Block*>;')
    t=t.replace('point[3]','point[M]').replace('const Trip &t, int depth, int corner, bool anchor','const Placements &t, int depth, int corner, U H').replace('auto valid =','int m=t.size();assert(m<=M); auto valid =')
    t=t.replace('if (corner == 1 && x + y + z > -2)','if ((corner&1 && x + y + z > -2)||(corner&2 && x+y-z>-2)||(corner&4&&x-y+z>-2)||(corner&8&&x-y-z>-2))')
    t=t.replace('for (int h = 0; h < 48; h++) {','for(U a=H;a;a&=a-1){int h=top(a);').replace('i < 3;','i < m;').replace('j < 3;', 'j < m;')
    t=t.replace('for (int i = 0; i < m; i++)\n        a[i]','for (int i = 0; i < 3; i++)\n        a[i]').replace('Id R{{-1, -1, -1}, h};','Id R{}; R.h=h; fill(R.point,R.point+M,-1);')
    t=t.replace(' || (anchor && !u && (j || G[h][0] != 1))','').replace('if (!p && anchor)','if (false)').replace('const Table &w, int budget','const Angular &w, int budget,U H').replace('w.b[','w[')
    t=t.replace('for (int j = nx; j < nx + 48; j++)\n        if (!force(col[j]))','for(U a=H;a;a&=a-1)\n        if (!force(col[nx+top(a)]))')
    assert 'anchor' not in t
    (where/'generated.hpp').write_text(t)
    if where!=D:(where/'try.cpp').write_text((D/'try.cpp').read_text())
    run(['c++' ,'-std=c++17','-O3','-I',str(where),'-I',str(D.parent/'certificate'),str(where/'try.cpp'),'-o',str(where/'try')],check=True)
if __name__=='__main__':create(D)
