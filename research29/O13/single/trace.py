from pathlib import Path
from sample import *
s=Path("clip.hpp").read_text()
s=s.replace("if(depth<=0||work>=budget)return true;","if(depth<=0||work>=budget){cerr<<\"limit \"<<work<<\" \"<<depth<<\" \"<<cone.k<<\" \"<<cone.rays.size()<<\" \"<<storage.size()<<\" \"<<trail.size()<<endl;return true;}")
s=s.replace("if(pick<0)return true;",'if(pick<0){cerr<<"fixed "<<work<<" "<<depth<<" "<<cone.k<<" "<<cone.rays.size()<<" "<<storage.size()<<" "<<trail.size()<<endl;return true;}')
s=s.replace("++work;","++work;")
Path("trace.hpp").write_text(s)
Path("trace.cpp").write_text(Path("clip.cpp").read_text().replace("clip.hpp","trace.hpp").replace("for(int g:input)if(b.test(S[g],steps,budget))out.push_back(g);",'for(int g:input){if(b.test(S[g],steps,budget))out.push_back(g);else cerr<<"clear "<<g<<" "<<b.work<<"\\n";}'))
for j in range(2):
 with open(f'trace{j}.in','w')as f:
    for i,R,S in records(open(f's{j}.out')):
       if i in [1359,1781,3601,3351]:save(i,R,S[:30],f)
