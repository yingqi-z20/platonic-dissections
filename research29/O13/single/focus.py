from pathlib import Path
from reach import D,generate
def make(folder=D):
    generate(folder)
    s=(folder/'poly.hpp').read_text()
    s=s[:s.rfind('};')]+(folder/'shrink.inc').read_text()+'};\n'
    (folder/'trim.hpp').write_text(s)
    s=(folder/'radius100.hpp').read_text().replace('struct Signs{','#include "trim.hpp"\nstruct Signs{\n const Cone *basecone=nullptr;\n map<Sgn,int> hints;')
    s=s.replace('    int g=form(s);','''    if(basecone){
       auto [it,added]=hints.try_emplace(s,-1);
       if(added)it->second=basecone->known(s);
       if(it->second>=0)return it->second;
    }
    int g=form(s);''')
    assert 'basecone->known' in s
    (folder/'tight.hpp').write_text(s)
    s=(folder/'reach.hpp').read_text().replace('"radius100.hpp"', '"tight.hpp"').replace('#include "poly.hpp"','bool reports=false;')
    s=s.replace('vector<int>&incoming):Signs(b,k),b(b){','vector<int>&incoming,const Cone *given=nullptr):Signs(b,k),b(b){\n      basecone=given;')
    s=s.replace('       Cone cone(k);','       Cone cone=basecone?*basecone:Cone(k);')
    s=s.replace('if(pick<0)return true;', 'if(pick<0)return polish(t,cone);')
    s=s.replace('   vector<int> trail,storage;', (folder/'focus.inc').read_text()+'   vector<int> trail,storage;')
    assert 'polish(t,cone)' in s and 'basecone=given' in s
    (folder/'focus.hpp').write_text(s)
    u=(folder/'reach.cpp').read_text().replace('reach.hpp','focus.hpp')
    u=u.replace('       for(int a:ids)if(b.test(S[input[a]],steps,budget,a))out.push_back(input[a]);','''       if(argc>=15){b.d_child=atoi(argv[9]);b.c_child=atoi(argv[10]);b.n_child=atoi(argv[11]);b.depth_child=atoi(argv[12]);b.budget_child=atoi(argv[13]);b.allow=atoi(argv[14]);}
       reports=argc>15;
       for(int a:ids){
          b.attempts=0;
          if(b.test(S[input[a]],steps,budget,a))out.push_back(input[a]);
       }''')
    assert 'b.attempts=0' in u
    (folder/'focus.cpp').write_text(u)
if __name__=='__main__':make()
