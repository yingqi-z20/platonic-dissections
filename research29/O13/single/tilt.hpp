#pragma once
#include "headers/consistency.hpp"
#include <cmath>
#include <numeric>
#include <unordered_set>
using Sgn=array<int,dim>;
using Set4=vector<int>;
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
int step[4]={-3,-1,-1,1};
struct Signs{
 const Problem&b;
 int k;
 Sgn high{};
 vector<Sgn> forms;
 map<Sgn,int> ids;
 vector<Set4> cond,req;
 vector<vector<int>> negative,positive;
 Forms shell[3][48]{};
 Signs(const Problem&b,int k):b(b),k(k){
    for(int i=0;i<3;i++)for(int h=0;h<48;h++)for(int j=0;j<3;j++){
       auto v=fg(b.d[i][j][h]);
       for(int a=0;a<4;a++)for(int x=0;x<k;x++){
          shell[i][h][a][x]=max(shell[i][h][a][x],v[a][x]);
          high[x]=max(high[x],v[a][x]);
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
       bool M[4]={};for(int j=0;j<3;j++){
          auto u=fg(b.d[i][j][h]);
          for(int a=0;a<4;a++) M[a]|=u[a]==shell[i][h][a];
       }
       for(bool ok:M)assert(ok);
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
    // The final coordinate epsilon is positive and arbitrarily small.
    int a=0,b=0;
    for(int x=0;x<k-1;x++){a|=s[x]<0;b|=s[x]>0;}
    if(a!=b)return a;
    if(mx(s)<=0)return true;
    if(mn(s)>=0)return false;
    int g=form(s);
    for(int t:C)if(t==g)return true;
    else if(badpair(s,forms[t],k))return false;
    C.push_back(g);return true;
 }
 bool row(const F&q,int i,int h,Set4&C){
    auto v=fg(q);for(int a=0;a<4;a++)v[a][k-1]=step[a];
    for(int a=0;a<4;a++){
        for(int j=0;j<k;j++)v[a][j]+=shell[i][h][a][j];
        if(!supply(C,v[a]))return false;
    }
    return true;
 }
 bool site(const F&q,Set4&C){
    auto v=fg(q);for(int a=0;a<4;a++)v[a][k-1]=step[a];
    for(auto &s:v){
       if(!supply(C,s))return false;
       for(int j=0;j<k;j++)s[j]=-100*s[j]-high[j];
       if(!supply(C,s))return false;
    }
    return true;
 }
};
