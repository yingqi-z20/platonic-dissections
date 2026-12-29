from pathlib import Path
from pole import D,buildpole
def build(folder=D):
    buildpole(folder)
    s=(folder/'pole.hpp').read_text()
    pos=s.index('      map<Key,int> vars;')
    s=s[:pos]+(folder/'chain.inc').read_text()+s[pos:]
    s=s.replace('int boost=max(0,d-3);','int boost=d;')
    (folder/'chain.hpp').write_text(s)
    a=(folder/'pole.cpp').read_text().replace('pole.hpp','chain.hpp').replace('groups[{c.high,c.axis}]','groups[{c.high,a}]')
    (folder/'chain.cpp').write_text(a)
if __name__=='__main__':build()
