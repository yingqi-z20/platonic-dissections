from pathlib import Path
s=Path('core.hpp').read_text().replace('#include "headers/consistency.hpp"','#include "front.hpp"')
s=s.replace('struct Bucket {','struct Bucket : Signs {').replace('int limit=50000):b(b){','int limit,int k):Signs(b,k),b(b){')
s=s.replace('info.required=p==0||helper.inside(q);','''Set4 need;
         bool maybe=site(q,need);
         info.required=p==0||(maybe&&need.empty())||helper.inside(q);
         if(!maybe)need={-1};
         req.push_back(need);''')
s=s.replace('auto it=vars.emplace(z,v);','''if(vars.count(z)&&vars.at(z)<0)continue;
            auto it=vars.emplace(z,v);''')
s=s.replace('inc.emplace_back();','''Set4 c;
              if(!row(q,i,h,c)){it.first->second=-1; continue;}
              cond.push_back(c);
              inc.emplace_back();''').replace('int v=vars.size();','int v=inc.size();')
Path('strong.hpp').write_text(s)
s=Path('sweep.cpp').read_text().replace('core.hpp','strong.hpp').replace('Bucket b(p,d,cut,limit);','Bucket b(p,d,cut,limit,k);')
Path('strong.cpp').write_text(s)
