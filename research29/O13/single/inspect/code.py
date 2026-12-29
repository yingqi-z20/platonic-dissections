"""Save the first parameter cones left by a propagation trial, for diagnostics."""
from pathlib import Path
D=Path(__file__).resolve().parent
S=D.parent
h=(S/'compact.hpp').read_text()
extra='''
   bool savecone(const Cone&c,int depth,int budget){
      cerr<<"res "<<depth<<" "<<work<<" "<<budget<<" "<<c.k<<" "<<c.rays.size()
          <<" clauses "<<count(state.begin(),state.end(),-1)<<" signs "<<state.size()<<" visited "<<trail.size()<<" vars "<<inc.size()<<endl;
      if(c.rays.size()<30)for(auto&a:c.rays){
        cerr<<" ray ";
        for(int j=0;j<k;j++)cerr<<" "<<a.w[j];
        cerr<<endl;
      }
      return true;
   }
'''
h=h.replace('   bool dfs(',extra+'   bool dfs(').replace('if(depth<=0||work>=budget)return true;', 'if(depth<=0||work>=budget)return savecone(cone,depth,budget);').replace('if(pick<0)return true;', 'if(pick<0)return savecone(cone,depth,budget);')
(D/'look.hpp').write_text(h)
(D/'look.cpp').write_text((S/'compact.cpp').read_text().replace('compact.hpp','look.hpp'))
