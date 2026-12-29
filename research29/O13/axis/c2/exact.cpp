#include <array>
#include <map>
#include <vector>
#include <set>
#include <iostream>
#include <algorithm>
#include <cassert>
using namespace std;
using B=array<int,13>;using D=array<int,6>;using T=pair<B,B>;
D diff(const B &b){
 D d{};
 for (int i=0;i<13;++i)if(b[i])
   for(int j=1;j<=6;++j)d[j-1]+=b[i]*b[(i+j)%13];
 return d;
}
template<typename Func>
void scan(int n,Func f){
 B b{};
 auto dfs=[&](auto&& rec,int j,int s)->void{
   if(!s){f(b);return;}
   for(int i=j;i<13;++i){
    ++b[i];rec(rec,i,s-1);--b[i];
   }
 };
 ++b[0];dfs(dfs,0,n-1);
}
bool best(const B &b){
 for(int v=2;v<=12;++v){
  for(int i=1;i<13;++i){
   if(b[i]<b[i*v%13])return false;
   if(b[i]>b[i*v%13])break;
  }
 }
 return true;
}
bool both(const B &b,const B&a){
 for(int v=2;v<=12;++v){
  int i=1;while(i<13&&b[i]==b[i*v%13])++i;
  if(i<13){assert(b[i]>b[i*v%13]);continue;}
  for(i=1;i<13;++i){
   if(a[i]<a[i*v%13])return false;
   if(a[i]>a[i*v%13])break;
  }
 }
 return true;
}

#include<numeric>
using namespace std;
B A,C;
int N;
vector<B> sign(const B&b){
 vector<B> S; B T;
 auto dfs=[&](auto&& rec,int i)->void{
    if(i==13){S.push_back(T);return;}
    for(int j=b[i];j>=-b[i]+2*(i==0);j-=2){T[i]=j;rec(rec,i+1);}
 };
 dfs(dfs,0);return S;
}
int main(){
 int j,m;long ok[50]={};
 while(cin>>j>>m){
    for(auto &x:A)cin>>x;for(auto&x:C)cin>>x;
    auto F=sign(A),G=sign(C);
    map<int,int> powers;
    for(auto &b:F){
       auto U=diff(b);int u=inner_product(b.begin(),b.end(),b.begin(),0);
       for(auto &d:G){
        int h=abs(u-inner_product(d.begin(),d.end(),d.begin(),0));if(h==1)continue;
        auto V=diff(d);
        for(int k=0;k<6&&h!=1;++k)h=gcd(h,U[k]-V[k]);
        if (h>1){int a=accumulate(b.begin(),b.end(),0),e=accumulate(d.begin(),d.end(),0); cout<<m<<" "<<h<<" "<<a<<" "<<e<<"\n";}
       }
    }
    if(!powers.empty())++ok[0];for(auto [p,n]:powers){assert(p<50);ok[p]++;}
 }
 for(int i=0;i<50;++i)if(ok[i])cout<<i<<" "<<ok[i]<<"\n";
}
