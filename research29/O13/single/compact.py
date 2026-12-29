from pole import D,buildpole
def compact(folder=D):
 buildpole(folder)
 s=(folder/'radius100.hpp').read_text().replace('using Set4=vector<int>;', 'using Set4=vector<int>;\n'+(folder/'packed.inc').read_text())
 s=s.replace('vector<Set4> cond,req;','vector<Small<4>> cond; vector<Set4> req;')
 (folder/'small.hpp').write_text(s)
 s=(folder/'pole.hpp').read_text().replace('radius100.hpp','small.hpp').replace('vector<vector<int>> inc;', 'vector<Small<3>> inc;')
 s=s.replace('map<F,int> orbit{{F{},0}};','unordered_map<F,int,Finger> orbit;orbit.reserve(5*limit);orbit.emplace(F{},0);')
 s=s.replace('map<Key,int> vars;', 'Index vars(b,pts,limit);inc.reserve(limit*18);cond.reserve(limit*18);node.reserve(limit);')
 start=s.index('            Key z{')
 end=s.index('              cond.push_back(c);',start)
 s=s[:start]+'''            Set4 c;
            if(!row(q,i,h,c))continue;
            int v=vars.find(G[h][0],add(mapF(h,q),b.t[i],-1),p,48*i+h);
            if(v==int(inc.size())){
'''+s[end:]
 s=s.replace('}else v=it.first->second;','}')
 (folder/'compact.hpp').write_text(s)
 s=(folder/'pole.cpp').read_text().replace('pole.hpp','compact.hpp')
 (folder/'compact.cpp').write_text(s)
if __name__=='__main__':compact()
