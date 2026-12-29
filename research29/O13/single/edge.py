from pathlib import Path
from spike import make,D
def add_edge(base=D):
    make(base)
    s=(base/'extended.hpp').read_text().replace('   set<vector<Sgn>> conditions;', (base/'edge.inc').read_text()+'   set<vector<Sgn>> conditions;')
    assert 'Sgn gaps' in s
    (base/'edge.hpp').write_text(s)
    s=(base/'spike.hpp').read_text().replace('extended.hpp','edge.hpp')
    (base/'around.hpp').write_text(s)
    s=(base/'spike.cpp').read_text().replace('spike.hpp','around.hpp')
    (base/'around.cpp').write_text(s)
if __name__=='__main__':add_edge()
