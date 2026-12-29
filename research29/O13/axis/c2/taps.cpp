#include <algorithm>
#include <array>
#include <map>
#include <iostream>
#include <vector>
#include <cassert>
using namespace std;
int key(int i,int j,int l){
 int a=min(j,l),b=max(j,l);
 if(a==i)return b;
 if(b==i)return a;
 return ((a*13+b)*13+i)+13;
}
using V=array<int,12>;
struct Term{int m,n,i,l;};
struct Bin{V r;vector<Term> M;};
int main(int argc,char**argv){
 int p=atoi(argv[1]),idx,n;int N=0,L=0,Z[6000]={},tick=0;
 while(cin>>idx>>n){
   int eps[13];V h[13]{};
   for(int i=0;i<13;i++){
      cin>>eps[i];for(int j=0;j<n;j++)cin>>h[i][j];
   }
   assert(cin);
   map<V,vector<Term>> H;
   for(int i=2;i<13;i++)for(int j=0;j<13;j++)for(int l=0;l<13;l++)if(eps[j]==eps[l]&&(j>=2||l>=2)){
      V r{};for(int q=0;q<n;q++)r[q]=h[i][q]+h[j][q]-h[l][q];
      auto &M=H[r];int a=max(j,1),b=max(l,1);
      M.push_back({key(i,a,b),key(a,i,b),i,b});
   }
   vector<Bin>B;
   for(auto &[r,X]:H)if(X.size()%2)B.push_back({r,X});
   sort(B.begin(),B.end(),[](auto&a,auto&b){return a.M.size()<b.M.size();});
   int count=0,best=0;
   for(int g=0;g<4096;g++){
      int mask=(g&2047)<<2;
      bool rev=g>>11;
      int minlen=10000;
      for(auto &b:B){
         tick+=2;
         int w=0;
         for(auto t:b.M){
            int sign=((mask>>t.i)^(mask>>t.l)^rev)&1;
            int u=sign?t.n:t.m;int &z=Z[u];
            if(z==tick)w--,z=tick+1;else w++,z=tick;
         }
         minlen=min(minlen,w);
         if(minlen<p)break;
      }
      best=max(best,minlen);
      count+=minlen>=p;
   }
   cout<<idx<<" "<<n<<" "<<count<<" "<<best<<"\n";N++;L+=count>0;
 }
 cerr<<N<<" "<<L<<endl;
}
