"""Rebuild the upper-gap checker with explicit propagation bounds."""
from pathlib import Path
import subprocess,sys
if not __debug__:
    raise SystemExit("assertions required")
here = Path(__file__).resolve().parent
old = here.parents[1]/'pairs/gap'
tmp = here/'work/countgap'
tmp.mkdir(parents=True, exist_ok=True)
def edit(name, pairs):
    t=(old/name).read_text()
    for a,b in pairs:
        assert t.count(a)==1,a
        t=t.replace(a,b)
    (tmp/name).write_text(t)
edit('simplex.hpp',[])
edit('corners.hpp',[
    ('struct Fact {','inline int maxheight=0;\nstruct Fact {'),
    ('bool intrinsic = false;','bool intrinsic = false;\n  int height=0;'),
    ('if (amount >= 2) {','''int height=1;
    for(const auto& f:fs) height=max(height, f.height+1);
    maxheight=max(maxheight,height);assert(height<=200);
    if (amount >= 2) {'''),
    ('Fact{0, positive}', 'Fact{0, positive, false, height}'),
    ('2 - amount, std::move(c)}','2 - amount, std::move(c), false, height}'),
])
edit('faces.hpp',[
    ('struct Faces {','inline long long nlater=0;\ninline int maxsteps=0;\nstruct Faces {'),
    ('if (bad) {','''if (bad) {
        // Keep the explored time bounded by a fixed multiple of
        // every positive delay. Record these conditions to cover
        // every real vector excluded by this clause.
        ++nlater;
        for(const auto &d:delays){
          Z large=(eval(f,x)+eval(d.f,x)-1)/eval(d.f,x);
          assert(large>=0&&large<=32);
          int steps=int(large);
          maxsteps=max(maxsteps,steps);
          conditions.push_back({32*d.f-f,0});
        }'''),
])
edit('check.cpp',[
    ('<< endl;\n  }\n}', '''<< endl;
  }
  cerr<<"r="<<k<<" max-height="<<maxheight<<" later="<<nlater<<" maxsteps="<<maxsteps<<endl;
}''')
])
edit('replay.py',[
    ('w = int(number)','w = int(number)\n            assert abs(w)<=10**6 and max(a,b,c)<=9'),
    ('constant > 0 and','constant > 0 and len(weights)<=10000 and')
])
edit('lattice.txt',[])
p=tmp/'prog'
extra=['-fsanitize=undefined','-fno-sanitize-recover=all'] if '--ubsan' in sys.argv else []
subprocess.run(['c++',*extra,'-O3','-std=c++17','-Wall','-Wextra',str(tmp/'check.cpp'),'-o',str(p)],check=True)
subprocess.run([sys.executable,'-B','-u',str(tmp/'replay.py'), str(p)],check=True)
