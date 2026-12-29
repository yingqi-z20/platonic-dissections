from pathlib import Path
from augment import augment,D

def build(folder=D):
    augment(folder)
    a=(folder/"radius.hpp").read_text().replace("int l=0,p=1,m=1,r=0;", "long long l=0,p=1,m=1,r=0;")
    a=a.replace("-10*s[j]-high[j]","-100*s[j]-high[j]")
    (folder/"radius100.hpp").write_text(a)
    s=(folder/"clip.hpp").read_text().replace('"radius.hpp"', '"radius100.hpp"')
    s=s.replace("struct Edge{", '#include "cap.hpp"\nstruct Edge{')
    s=s.replace('int limit,int k):Signs(b,k),b(b){','''int limit,int k, const Sgn &base, const vector<int>&ids, const vector<Cap>&caps):Signs(b,k),b(b){
      high=base;
      for(int i:ids){
         auto &rows=cuts[i];
         for(auto &clause:caps[i].distinct){
            rows.emplace_back();
            for(auto &f:clause)rows.back().push_back(form(f));
         }
      }''')
    s=s.replace('       if(depth<=0||work>=budget)return true;\n       int pick=-1,best=0;', '''       int pick=-1,best=0;
       for(auto &clause:*clauses){
          int ready=0,open=0,last=-1;
          for(int j:clause){
             if(state[j]==1){ready=1;break;}
             if(state[j]==-1){open++;last=j;}
          }
          if(ready)continue;
          if(!open)return false;
          if(open==1)return bound(last,true)&&dfs(t,depth,budget,next);
          pick=last;best=10000000;
       }
       if(depth<=0||work>=budget)return true;''')
    s=s.replace('   bool test(const Grammar&t,int depth,int budget){','''   map<int,vector<vector<int>>> cuts;
   const vector<vector<int>>*clauses;
   bool test(const Grammar&t,int depth,int budget,int id){
      clauses=&cuts.at(id);''')
    assert 'open==1' in s and 'clauses=&' in s
    (folder/'power.hpp').write_text(s)
    a=(folder/'clip.cpp').read_text().replace('clip.hpp','power.hpp')
    i=a.index("    Bucket b")
    j=a.index("    left+=",i)
    a=a[:i]+'''    Signs s(p,k);
    vector<Cap> caps;map<Sgn,vector<int>> groups;
    for(int a=0;a<int(input.size());a++){
       caps.emplace_back(s,S.at(input[a]));
       auto& c=caps.back();
       if(compat(Cone(k),c.distinct))groups[c.high].push_back(a);
    }
    vector<int>out;
    size_t nn=0,ff=0;
    for(auto &[base,ids]:groups){
       Bucket b(p,d,cut,limit,k,base,ids,caps);nn+=b.node.size();ff+=b.forms.size();
       for(int a:ids)if(b.test(S[input[a]],steps,budget,a))out.push_back(input[a]);
    }
    sort(out.begin(),out.end());
''' +a[j:]
    a=a.replace('<<b.node.size()<<" "<<b.forms.size()', '<<nn<<" "<<ff')
    (folder/'power.cpp').write_text(a)
if __name__=='__main__':
    build()
