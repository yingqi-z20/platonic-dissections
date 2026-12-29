#include "clip.hpp"
#include "extended.hpp"
#include <fstream>
int main(int argc,char**argv){
 init();
 string name;int n,m,ac;
 ifstream f(argv[1]);
 f>>name>>ac>>n>>m;assert(f&&ac==4);
 vector<Grammar>S;
 for(int j=0;j<n;j++){Seq a;for(U&x:a)f>>x;S.emplace_back(a);}
 int i,k;int count=0,zero=0,improved=0,high=0,eliminated=0,constrained=0;
 while(cin>>i>>k){
   T t{};assert(k<=dim);
   for(int j=0;j<k;j++)for(auto&v:t)for(int&x:v[j])cin>>x;
   int num;cin>>num;
   Problem p(t,4); Signs q(p,k);
   for(int j=0;j<num;j++){
      int g;cin>>g; Cap c(q,S.at(g));++count;
      zero+=c.r==Sgn{};improved+=scorev(c.r)>scorev(c.minbound);high+=scorev(c.high)>10*scorev(q.high);
      if(!compat(Cone(k),c.distinct)){++eliminated;continue;}
      constrained+=!c.distinct.empty();
      if(argc>2){
         cout<<i<<" "<<g<<" "<<c.distinct.size()<<" "<<scorev(q.high)<<" "<<scorev(c.high)<<" "<<scorev(c.minbound)<<" "<<scorev(c.r)<<" "<<scorev(c.major);
         for(auto&a:c.distinct)cout<<" "<<a.size();
         cout<<endl;
      }
   }
 }
 cerr<<count<<" zero "<<zero<<" improved "<<improved<<" high "<<high<<" elim "<<eliminated<<" constrained "<<constrained<<endl;
}
