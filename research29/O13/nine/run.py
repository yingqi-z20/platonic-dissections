from pathlib import Path
import sys
from subprocess import run
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'ten'))
from importlib.util import module_from_spec,spec_from_file_location

def module(path,name):
    spec=spec_from_file_location(name,path)
    mod=module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
ten=module(D.parent/'ten/run.py','ten')
from localize import opposite,adjacent,build

branches="l0 l1 l2 l2b l3 l4 l5 t0 t1 t2 t3 u0 u1 u2 u3 ba bo".split()
def setup(tmp,i):
    tmp.mkdir(exist_ok=True)
    ten.sources(tmp)
    for j,k in [(0,0),(1,0),(2,0),(3,2),(4,1),(5,2),('2b',3)]:
       def ray(a,b):
           zero=(0,0,0);mid=(b,b,0);v=(a+b,a+b,0)
           return [mid+v+zero,v+mid+zero,v+zero+mid,zero+v+mid][k]
       a,b,c=ray(1,0),ray(1,1),ray(0,1)
       with (tmp/f'l{j}.txt').open('w')as f:
          for n,r in enumerate([[a,b],[b],[b,c]]):print(n,len(r),*sum(r,()),-1,file=f)
    for j in range(4):
       (tmp/f'u{j}.txt').write_bytes((tmp/f't{j}.txt').read_bytes())
    H=[165379487209065,115901460998505,1099494850815][i]
    s=(D.parent/'single/headers/probe.hpp').read_text().replace('(U(1) << 48) - 1',f'{H}ULL').replace('S[i] |= bit(h);','S[i] |= bit(h)&ALL;')
    assert 'bit(h)&ALL' in s and f'ALL = {H}ULL' in s
    (tmp/'probe.hpp').write_text(s)
    folder=D.parent/'singleton'
    src=(folder/'tile.hpp').read_text()
    (tmp/'tile.hpp').write_text('#include "pieces.hpp"\nnamespace singles{\n'+src[src.index('struct Sites'):])
    (tmp/'filter.cpp').write_bytes((folder/'filter.cpp').read_bytes())
    h=(D.parent/'ten/hop.cpp').read_text().replace('t.B->places[top(v)]','t.z[1]->slot[top(v)]').replace('pop(rem) != 4','pop(rem) != 6').replace('active == 1 || active == 2','active == 1')
    assert 't.z[1]->slot' in h and 'pop(rem) != 6' in h
    (tmp/'hop.cpp').write_text(h)
    for k in ['filter','hop']:
       run(['c++','-O3','-std=c++17','-I',tmp,'-I',D,tmp/(k+'.cpp'),'-o',tmp/k],check=True)
    run(['c++','-O3','-std=c++17',D/'vertex.cpp','-o',tmp/'vertex'],check=True)
    run([tmp/'vertex',str(i),tmp/f'd{i}'],check=True)
    (tmp/f'd{i}l2b.in').write_bytes((tmp/f'd{i}l2.in').read_bytes())

if __name__=='__main__':
    for i in map(int,sys.argv[1]):
       where=D/f'q{i}'
       for key in (sys.argv[2].split(',') if len(sys.argv)>2 else ['init']+branches):
          if key=='init':setup(where,i)
          else:ten.check(where,i,key,*map(int,sys.argv[3:]))
