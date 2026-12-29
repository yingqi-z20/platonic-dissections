#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <vector>
#include <numeric>
#include <cstdint>
#include <cstring>
#include <string>
#include <fstream>
#ifdef NDEBUG
#error Keep_assertions_enabled
#endif
using namespace std;
using P=array<int,4>;
using L=array<int,11>;
vector<P> perms;
vector<P> layer(int n){
    vector<P> v;
    for(int a=0;a<=n;a++)for(int b=0;b<=n-a;b++)for(int c=0;c<=n-a-b;c++)v.push_back({a,b,c,n-a-b-c});
    return v;
}
int id(const vector<P>& v,P x){
    auto it=lower_bound(v.begin(),v.end(),x);assert(it!=v.end()&&*it==x);
    return it-v.begin();
}
P mapto(int i,P a){
    P b{};for(int j=0;j<4;j++)b[perms[i][j]]=a[j];
    return b;
}
static int firstbit(unsigned long long z){return __builtin_ctzll(z);}
using Word=unsigned long long;
struct Data{
    int d,N,nT,nS,nW,r,need;
    vector<P> T,S,W,orbs;
    int mult[12]={},orb[300],pre[56][300],dst[56][300],re[56][24],su[24][300],to[24][300];
    Word support[300]={};
    void init(int h,int n){
        if(perms.empty()){
            P q{0,1,2,3};
            do{perms.push_back(q);}while(next_permutation(q.begin(),q.end()));
        }
        d=h;N=n;T=layer(n);S=layer(n-h);W=layer(h);
        nT=T.size();nS=S.size();nW=W.size();need=nT/11;
        assert(nW<=56&&nT<=300&&nT%11==0);
        orbs.clear();memset(mult,0,sizeof(mult));memset(support,0,sizeof(support));
        for(int i=0;i<nS;i++){
            P z=S[i];if(is_sorted(z.begin(),z.end()))orbs.push_back(z);
        }
        r=orbs.size();assert(r<=12);
        for(int i=0;i<nS;i++){
            P z=S[i];sort(z.begin(),z.end());
            mult[orb[i]=id(orbs,z)]++;
            for(int k=0;k<24;k++){int t=id(S,mapto(k,S[i]));su[k][t]=i;to[k][i]=t;}
        }
        memset(pre,-1,sizeof(pre));
        for(int w=0;w<nW;w++){
            for(int k=0;k<24;k++)re[w][k]=id(W,mapto(k,W[w]));
            for(int t=0;t<nS;t++){
                P x=S[t];for(int j=0;j<4;j++)x[j]+=W[w][j];
                int i=id(T,x);pre[w][i]=t;dst[w][t]=i;support[i]|=1ULL<<w;
            }
        }
    }
};
