from pathlib import Path
s=Path('strong.hpp').read_text()
s=s.replace('seen.resize(node.size());','seen.resize(node.size()); prepare();').replace('   bool setval',Path('gate.inc').read_text()+'   bool setval')
s=s.replace('status[r]=v;','status[r]=v; if(v)for(int f:cond[r])if(!bound(f,true))return false;')
s=s.replace('if(!must&&(may==t.full||(!may&&!L.required)))return true;','if(!must&&may==t.full)return true;')
s=s.replace('if(!must&&!L.required)every=0;','if(!must&&!active[p]){every=0;if(!some&&!vacancy(p))return false;}')
s=s.replace('U forbid=', 'if(!shared(t,p,some,every&twice&~must))return false; U forbid=')
s=s.replace('queue.clear();setval(seed,1);','''queue.clear();geoq.clear();
      fill(state.begin(),state.end(),-1);fill(reached.begin(),reached.end(),0);
      for(int i=0;i<int(node.size());i++)active[i]=node[i].required;
      if(!setval(seed,1))return false;''')
s=s.replace('||!queue.empty()){','''||!queue.empty()||!geoq.empty()){
          if(!geoq.empty()){
             int f=geoq.back();geoq.pop_back();if(!apply(f))return false;
             continue;
          }''')
Path('gate.hpp').write_text(s)
s=Path('strong.cpp').read_text().replace('strong.hpp','gate.hpp').replace('b.inc.size()', 'b.forms.size()')
Path('gate.cpp').write_text(s)
