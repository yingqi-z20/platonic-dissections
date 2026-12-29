#pragma once
#include "headers/consistency.hpp"
#include <cmath>
#include <numeric>
#include <unordered_set>
using Sgn=array<int,dim>;
using Set4=vector<int>;
// Hashing only accelerates lookup. All matches compare the complete key.
struct Finger {
  uint64_t operator()(const F&f, int vertex=0)const {
     uint64_t h=vertex;
     for(const auto&v:f)for(int x:v)h=h*0x9e3779b97f4a7c15ULL+uint64_t(x);
     h=(h^(h>>32))*0xbf58476d1ce4e5b9ULL;
     h=(h^(h>>27))*0x94d049bb133111ebULL;
     return h^(h>>31);
  }
};
template<int N> struct Small {
   int a[N]{},size_=0;
   Small()=default;
   Small(const vector<int>&v){for(int x:v)push_back(x);}
   int front()const{return a[0];}
   int back()const{return a[size_-1];}
   const int*begin()const{return a;}
   const int*end()const{return a+size_;}
   int size()const{return size_;}
   bool empty()const{return !size_;}
   void push_back(int v){assert(size_<N);a[size_++]=v;}
};
struct Index {
   struct Entry { int code,next; uint32_t tag; };
   vector<Entry> slots;
   vector<int> heads;
   const Problem& b;
   const vector<F>& pts;
   Index(const Problem&w,const vector<F>& p,int n):b(w),pts(p){
      int k=1024;
      while(k<12*n)k*=2;
      heads.assign(k,-1);slots.reserve(18*n);
   }
   int find(int vertex, const F&q,int p,int code){
       uint64_t key=Finger{}(q,vertex);
       int&first=heads[key&(heads.size()-1)];
       uint32_t sig=uint32_t(key>>32);
       for(int t=first;t>=0;t=slots[t].next){
           const auto &r=slots[t];
           if(r.tag!=sig)continue;
           int h=r.code%48,g=r.code/48%3,u=r.code/144;
           if(G[h][0]==vertex&&add(mapF(h,pts.at(u)),b.t[g],-1)==q)return t;
       }
       assert(p<1000000&&code>=0&&code<144);
       slots.push_back({p*144+code,first,sig});
       first=int(slots.size())-1;
       return first;
   }
};

int gcdv(const Sgn&a){int d=0;for(auto x:a)d=gcd(x,d);return d;}
int mx(const Sgn&a){return *max_element(a.begin(),a.end());}
int mn(const Sgn&a){return *min_element(a.begin(),a.end());}
// ax<=0, bx<=0 cannot hold for a positive vector x if a+t*b>=0, nonzero, with t>=0.
bool badpair(const Sgn&a,const Sgn&b,int n){
 long long l=0,p=1,m=1,r=0;
 for(int j=0;j<n;j++){
    if(b[j]==0){if(a[j]<0)return false; continue;}
    if(b[j]>0){ if(l*b[j]<-p*a[j])l=-a[j],p=b[j];}
    else {if(a[j]<0)return false;if(m*(-b[j])>r*a[j])m=a[j],r=-b[j];}
 }
 if(l*r!=p*m)return l*r<p*m;
 for(int j=0;j<n;j++)if(a[j]*p+b[j]*l)return true;
 return false;
}
using Forms=array<Sgn,4>;
Forms fg(const F&f){
 Forms x{};
 for(int b=0;b<4;b++)for(int j=0;j<dim;j++)
    x[b][j]=f[j][0]+((b&1)?1:-1)*f[j][1]+((b&2)?1:-1)*f[j][2];
 return x;
}
struct Signs{
 const Problem&b;
 int k;
 Sgn high{};
 vector<Sgn> forms;
 map<Sgn,int> ids;
 vector<Small<8>> cond; vector<Set4> req;
 vector<vector<int>> negative,positive;
 Forms shell[3][48]{},rear[3][48]{};
 Signs(const Problem&b,int k):b(b),k(k){
    for(int i=0;i<3;i++)for(int h=0;h<48;h++)for(int j=0;j<3;j++){
       auto v=fg(b.d[i][j][h]);
       for(int a=0;a<4;a++)for(int x=0;x<k;x++){
          shell[i][h][a][x]=max(shell[i][h][a][x],v[a][x]);
          high[x]=max(high[x],v[a][x]);rear[i][h][a][x]=min(rear[i][h][a][x],v[a][x]);
       }
    }
    bool match=false;
    for(int i=0;i<3;i++)for(int j=0;j<3;j++)for(int h=0;h<48;h++){
       auto v=fg(b.d[i][j][h]);
       for(auto&u:v)match|=u==high;
    }
    assert(match);
    // Each support here is a linear lower bound for 20*N, valid on the entire cone.
    for(int&x:high)x*=11;
    auto score=[](const Sgn&a){return accumulate(a.begin(),a.end(),0);};
    for(int i=0;i<3;i++)for(int j=0;j<3;j++)for(int h=0;h<48;h++){
        Sgn v{};
        for(int x=0;x<k;x++)v[x]=13*(b.d[i][j][h][x][0]+b.d[i][j][h][x][1]);
        if(score(v)>score(high))high=v;
    }
    for(int i=0;i<3;i++)for(int h=0;h<48;h++){
       bool M[4]={},R[4]={};for(int j=0;j<3;j++){
          auto u=fg(b.d[i][j][h]);
          for(int a=0;a<4;a++) {M[a]|=u[a]==shell[i][h][a];R[a]|=u[a]==rear[i][h][a];}
       }
       for(bool ok:M)assert(ok);for(bool ok:R)assert(ok);
    }
 }
 int form(Sgn s){
    int m=gcdv(s);
    if(m>1)for(int&x:s)x/=m;
    auto r=ids.emplace(s,forms.size());
    if(r.second)forms.push_back(s);
    return r.first->second;
 }
 bool supply(Set4&C,const Sgn&s){
    if(mx(s)<=0)return true;
    if(mn(s)>=0)return false;
    int g=form(s);
    for(int t:C)if(t==g)return true;
    else if(badpair(s,forms[t],k))return false;
    C.push_back(g);return true;
 }
 bool row(const F&q,int i,int h,Set4&C){
    auto v=fg(q);
    for(int a=0;a<4;a++){
        Sgn w{};
        for(int j=0;j<k;j++){
          w[j]=-100*(v[a][j]+rear[i][h][a][j])-high[j];
          v[a][j]+=shell[i][h][a][j];
        }
        if(!supply(C,w))return false;
        if(!supply(C,v[a]))return false;
    }
    return true;
 }
 bool site(const F&q,Set4&C){
    auto v=fg(q);
    for(auto &s:v){
       if(!supply(C,s))return false;
       for(int j=0;j<k;j++)s[j]=-100*s[j]-high[j]+(j==k-1);
       if(!supply(C,s))return false;
    }
    return true;
 }
};
