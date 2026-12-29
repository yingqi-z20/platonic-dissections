#include "frame.hpp"
using namespace frame;
int main(int argc,char**argv){
   start();
   int k=atoi(argv[1]),r=atoi(argv[2]);
   auto A=shapes(k,true);
   cerr<<"shapes "<<A.size()<<" t "<<double(clock())/CLOCKS_PER_SEC<<endl;
   long long passed=0,gaps=0,slots=0,topsize=0,big=0,paired=0,free=0,both=0;
   map<int,long long> stat;
   for(auto v:A){
      Fill x(v);x.forced(r);
      if(x.gaps.empty())continue;
      passed++;
      gaps+=x.gaps.size();
      for(auto&[w,list]:x.gaps){
         slots+=list.size();
         topsize=max(topsize,(long long)list.size());
         if(k==7&&r==6)for(U m=w;m;m=(m-1)&w)if(pop(m)==3&&m<(w^m)){
            paired++;
            if(normalize(m)==normalize(w^m))free++;
         }
      }
      big=max(big,(long long)x.gaps.size());
      stat[x.gaps.size()]++;
   }
   cerr<<"pass "<<passed<<" gaps "<<gaps<<" options "<<slots<<" maxgroup "<<topsize<<" maxgaps "<<big<<" pairs "<<paired<<" equal "<<free<<" t "<<double(clock())/CLOCKS_PER_SEC<<endl;
   for(auto [s,c]:stat)cerr<<s<<"x"<<c<<" ";
   cerr<<endl;
}
