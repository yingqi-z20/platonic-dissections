#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
using m=uint32_t;
constexpr int n=30;
m all=(m(1)<<n)-1;
int d,op[20],M[120][n],T[20][6],O[10][3],SUM[20][20][20],R[120];
m action(int g,m K){
    m r=0;
    while(K){
        r|=m(1)<<M[g][__builtin_ctz(K)];
        K&=K-1;
    }
    return r;
}
struct mix{int x,y,w,s;};
struct Leaf{int i,j,k;};
int main(){
    int size;
    cin>>size>>d;
    for(auto &r:M)for(int &u:r)cin>>u;
    for(int x=0;x<20;x++)for(int &g:T[x]){cin>>g;R[g]=x;}
    for(int &o:op)cin>>o;
    for(auto &r:SUM)for(auto &s:r)for(auto &i:s)cin>>i;
    for(auto &r:O)for(int &i:r)cin>>i;
    long long ck=0,cm=0;
    map<int,int>sizes;
    int total=1;for(int i=0;i<10;i++)total*=3;
    for(int t=0;t<total;t++){
        m K=0;
        int v=t;
        for(auto &r:O){
            K|=m(1)<<r[v%3];
            v/=3;
        }
        m U[120];
        for(int i=0;i<120;i++)U[i]=action(i,K);
        bool ok=true;
        for(int g:T[d])if(U[g]<K){ok=false;break;}
        if(!ok)continue;
        ++ck;
        vector<mix>pairs;
        for(int g:T[d])for(int h:T[d])if(g<h && !(U[g]&U[h]))
           for(int j=0;j<120;j++)if(R[j]!=d && R[j]!=op[d] && (U[g]|U[h]|U[j])==all)
             pairs.push_back({g,h,j,R[j]});
        if(pairs.empty())continue;
        sizes[int(pairs.size())]++;
        ++cm;
        cout<<K<<' '<<pairs.size()<<' ';
        for(auto p:pairs)cout<<p.x<<' '<<p.y<<' '<<p.w<<' '<<p.s<<' ';
        cout<<'\n';
    }
    cerr<<"candidates "<<ck<<", mix "<<cm<<", sizes ";
    for(auto p:sizes)cerr<<p.first<<":"<<p.second<<' ';cerr<<'\n';
}
