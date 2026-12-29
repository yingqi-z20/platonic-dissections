from pathlib import Path
from power import D,build

def make(folder=D):
    build(folder)
    s=(folder/"power.hpp").read_text().replace('"cap.hpp"', '"extended.hpp"')
    s=s.replace('const vector<Cap>&caps):Signs','const vector<Cap>&caps,const vector<Grammar>&all,const vector<int>&incoming):Signs')
    s=s.replace('      map<Key,int> vars;', (folder/'seeds.inc').read_text()+'      map<Key,int> vars;')
    assert 'int boost=' in s
    (folder/'spike.hpp').write_text(s)
    a=(folder/'power.cpp').read_text().replace('power.hpp','spike.hpp').replace('    Problem p(t,4);','    T scale=t;for(auto&m:scale)for(auto&v:m)for(int&x:v)x*=2;\n    Problem p(scale,4);')
    a=a.replace('k,base,ids,caps);','k,base,ids,caps,S,input);')
    (folder/'spike.cpp').write_text(a)
if __name__=='__main__':make()
