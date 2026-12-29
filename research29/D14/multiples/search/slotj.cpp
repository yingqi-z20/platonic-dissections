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
        vector<array<int,3>> blocks;
    for(int b=0;b<20;b++)for(int g:T[b])for(int h:T[b])for(int k:T[b])
        if(g<h&&h<k)blocks.push_back({g,h,k});
    m J;
    m L[120];
    vector<array<m,120>> choices;
    for(int i=0;i<30;i++)for(int k=0;k<i;k++)for(int u=0;u<k;u++)for(int v=0;v<u;v++){
        J=(m(1)<<i)|(m(1)<<k)|(m(1)<<u)|(m(1)<<v);
        bool ok=false;
        for(auto t:blocks){
            auto [a,b,c]=t;
            if(R[a]!=d)continue;
            if(__builtin_popcount(action(a,J)|action(b,J)|action(c,J))==12){ok=true;break;}
        }
        if(!ok)continue;
        array<m,120> A;
        for(int h=0;h<120;h++)A[h]=action(h,J);
        choices.push_back(A);
    }
    cerr<<"J candidates "<<choices.size()<<'\n';
    m K;
    int count;
    int cases=0,solutions=0;
    while(cin>>K>>count){
      ++cases;
      m U[120];
      for(int i=0;i<120;i++)U[i]=action(i,K);
      vector<mix> P(count);
      for(auto& [x,y,w,s]:P)cin>>x>>y>>w>>s;
      vector<array<int,3>> tri;
      for(auto b:blocks)if((U[b[0]]|U[b[1]]|U[b[2]])==all)tri.push_back(b);
      for(auto &L:choices){
        // List the rays supporting each 12-slot mask.
        constexpr int B=2048;
        struct Node{int next,t; m mask;};
        int head[B]={};
        Node pool[401];int tail=0;
        auto hash=[](m u){return (u*2654435769U)>>(32-11);};
        for(int z=0;z<(int)tri.size();z++){
            auto [i,j,k]=tri[z];
            m t=L[i]|L[j]|L[k];
            if(__builtin_popcount(t)!=12)continue;
            int h=hash(t);
            ++tail;pool[tail]={head[h],z,t};head[h]=tail;
        }
        if(!tail)continue;
        for(auto [g,h,l,s]:P){
            m M=L[g]|L[h];
            if(__builtin_popcount(M)!=8)continue;
            for(int a=0;a<20;a++){
                int b=SUM[s][d][a];
                if(b<0||a==op[s])continue;
                for(int w:T[b]){
                    if(M&U[w])continue;
                    m m2=all^(M|U[w]);
                    for(int q2=head[hash(m2)];q2;q2=pool[q2].next){
                      if(pool[q2].mask!=m2)continue;
                      for(int y:T[a]){
                        if((L[w]&L[y])||(L[l]&U[y]))continue;
                        for(int z:T[op[a]]){
                           if(((L[w]|L[y])&U[z])||(L[z]&(L[l]|U[y])))continue;
                           m m0=all^(L[w]|L[y]|U[z]);
                           m m1=all^(L[z]|L[l]|U[y]);
                           for(int q0=head[hash(m0)];q0;q0=pool[q0].next){
                             if(pool[q0].mask!=m0)continue;
                             for(int q1=head[hash(m1)];q1;q1=pool[q1].next){
                                if(pool[q1].mask!=m1)continue;
                                ++solutions;
                                cout<<K<<' '<<L[0]<<' '<<g<<' '<<h<<' '<<l<<' '<<w<<' '<<y<<' '<<z;
                                for(int t:{q0,q1,q2})for(int u:tri[pool[t].t])cout<<' '<<u;
                                cout<<'\n';
                             }
                           }
                        }
                      }
                    }
                }
            }
        }
      }
    }
    cerr<<"K "<<cases<<" found "<<solutions<<'\n';
}
