#include "generated.hpp"
static map<U, Block> blocks;
int main(int argc,char**argv){
 init();int m,n,v;U H;
 int last=argc==2?atoi(argv[1]):12;
 while(cin>>m>>n>>v>>H){
   vector<Angular> tables;
   for(int i=0;i<n;i++){
      Angular T;
      for(int j=0;j<m;j++){
        U mask;cin>>mask;assert(!(mask&~H));T.push_back(&blocks.try_emplace(mask,mask).first->second);
      }
      tables.push_back(T);
   }
   vector<int> count;
   for(int i=0;i<v;i++){
      Placements t(m);
      int scale=0;
      for(auto&a:t){
        for(int&u:a)cin>>u;
        assert((a[0]+a[1]+a[2])%2==0);
        for(auto &b:t){ int h=0;for(int j=0;j<3;j++)h=max(h,abs(a[j]-b[j]));scale=max(scale,h);}
      }
      assert(cin);
      vector<int> active;
      for(int j=0;j<n;j++)active.push_back(j);
      vector<V> jobs={{0,0,32},{1,0,32},{2,0,40},{max(3,scale),0,60},{max(3,scale),1,40},{scale+1,0,110},{scale+1,1,120},{scale+2,0,300},{scale+2,1,300},{scale+3,0,500},{scale+3,1,500},{scale+4,0,1500},{scale+4,1,1500}};
      if(count.empty())count.resize(jobs.size()+1);
      count[0]+=n;
      int k=0;
      for(auto[d,w,cap]:jobs){
        if(active.empty())break;
        if(d<=last&&d<=12){
          Board b(t,d,w,H);
          int p=0;
          for(int j:active)if(b.check(tables[j],cap,H))active[p++]=j;
          active.resize(p);
        }
        count[++k]+=active.size();
      }
      if(!active.empty()){
          cout<<i<<" "<<active.size();
          for(auto&a:t)for(int x:a)cout<<" "<<x;
          for(int j:active)cout<<" "<<j;
          cout<<endl;
      }
      if(i%100==0||i+1==v){
        cerr<<i+1<<"/"<<v;for(int x:count)cerr<<" "<<x;cerr<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
      }
   }
 }
}
