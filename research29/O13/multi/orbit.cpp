#include "generated.hpp"
#include <numeric>
map<U,Block> dict;
using Masks=vector<U>;
using Z=array<int,9>;
Z coeffs[2][48];
int par[48];
void initrank(){
 for(int i=0;i<48;i++){
    int a=abs(G[i][0]),b=abs(G[i][1]);
    par[i]=a%3+1==b?1:-1;
    for(int j=0;j<3;j++){
       int e=G[i][j],k=3*j+abs(e)-1;
       coeffs[0][i][k]=1;coeffs[1][i][k]=e>0?1:-1;
    }
 }
}
int det(Z z){int s=0; for(int i=0;i<3;++i)s+=z[i]*(z[3+(i+1)%3]*z[6+(i+2)%3]-z[3+(i+2)%3]*z[6+(i+1)%3]);return s;}
bool possible(const Masks&S){
 int v=0;for(U mask:S)for(U x=mask;x;x&=x-1)v^=1<<(top(x)/8);
 if(pop(v)!=3)return false;
 for(int t=0;t<8;++t){
    Z z{};
    for(U mask:S)for(U x=mask;x;x&=x-1){
       int i=top(x),w=1;
       if(t&2)w*=par[i];
       if(t&4&&G[i][0]*G[i][1]*G[i][2]<0)w=-w;
       for(int j=0;j<9;++j)z[j]+=coeffs[t%2][i][j]*w;
    }
    if(!det(z))return true;
 }
 return false;
}
U left(int h,U m){
 U a=0;
 for(;m;m&=m-1)a|=bit(pr[h][top(m)]);
 return a;
}
vector<Angular> tables(const vector<Masks>&K,U H){
 vector<Angular> L;
 Masks S;
 auto search=[&](auto&& rec,int d,U T)->void{
    if(d==int(K.size())){
       if(!possible(S))return;
       Angular t;for(auto x:S)t.push_back(&dict.try_emplace(x,x).first->second);
       L.push_back(t);return;
    }
    for(U x:K[d]){
      U J=0;bool valid=true;
      for(U a=T;a;a&=a-1){
         U y=left(top(a),x);
         if(y<x){valid=false;break;}
         if(y==x)J|=bit(top(a));
      }
      if(valid){S.push_back(x);rec(rec,d+1,J);S.pop_back();}
    }
 };
 search(search,0,H);
 return L;
}
int main(int argc,char**argv){
 init();initrank();int m,v;U H;
 int last=argc==2?atoi(argv[1]):12;
 while(cin>>H>>m>>v){
   vector<Masks>K(m);
   for(auto&q:K){
      int s;cin>>s;q.resize(s);
      for(U&x:q){cin>>x;assert((x&~H)==0);}
   }
   auto S=tables(K,H);
   int n=S.size();
   cerr<<"tables "<<n<<" points "<<v<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
   map<vector<U>,vector<int>> cache;
   vector<long long> count;
   for(int i=0;i<v;++i){
      Placements t(m);
      int scale=0;
      for(auto&a:t){
        for(int&u:a)cin>>u;
        assert((a[0]+a[1]+a[2])%2==0);
        for(auto &b:t)for(int j=0;j<3;j++)scale=max(scale,abs(a[j]-b[j]));
      }
      assert(cin);
      Board seed(t,0,0,H);Masks pool(m);
      for(Nxt d:seed.darts[0])pool[d.axis]|=bit(seed.vars[d.r].h);
      auto it=cache.try_emplace(pool);
      if(it.second){
         for(int j=0;j<n;++j)if(seed.check(S[j],32,H))it.first->second.push_back(j);
      }
      vector<int> active=it.first->second;
      vector<V> jobs={{1,0,30},{2,0,40},{max(3,scale),0,60},{max(3,scale),1,40},{scale+1,0,110},{scale+1,1,120},{scale+2,0,300},{scale+2,1,300},{scale+3,0,500},{scale+3,1,500},{scale+4,0,1500},{scale+4,1,1500}};
      if(count.empty())count.resize(jobs.size()+2);
      count[0]+=n;count[1]+=active.size();
      int k=1;
      for(auto[d,w,cap]:jobs){
        if(active.empty())break;
        if(d<=last&&d<=12){
          Board b(t,d,w,H);
          int q=0;
          for(int j:active)if(b.check(S[j],cap,H))active[q++]=j;
          active.resize(q);
        }
        count[++k]+=active.size();
      }
      if(!active.empty()){
          cout<<i<<" "<<active.size()<<" "<<m<<" "<<H;
          for(auto&a:t)for(int x:a)cout<<" "<<x;
          cout<<"\n";
          for(int j:active){for(auto b:S[j])cout<<b->m<<" ";cout<<"\n";}
          cout<<flush;
      }
      if(i%50==0||i+1==v){
        cerr<<i+1<<"/"<<v;for(auto x:count)cerr<<" "<<x;cerr<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
      }
   }
 }
}
