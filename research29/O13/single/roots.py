from pathlib import Path
s=Path('deeper.hpp').read_text().replace('struct Bucket : Signs {','F extra;\nstruct Bucket : Signs {').replace('Matrix helper(b,0,0);','''if(!zero(extra)){
        for(int u:K)orbit.emplace(mapF(u,extra),1);
        pts.push_back(extra);level.push_back(0);
      }
      Matrix helper(b,0,0);''')
Path('roots.hpp').write_text(s)
s=Path('deeper.cpp').read_text().replace('deeper.hpp','roots.hpp').replace('vector<int> input;','''extra={};for(int j=0;j<k;j++)for(int&v:extra[j])cin>>v;
    vector<int> input;''')
Path('roots.cpp').write_text(s)
