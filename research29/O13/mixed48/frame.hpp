#pragma once
#include "../certificate/probe.hpp"
#include <ctime>
#include <fstream>
#include <numeric>
#include <unordered_set>
namespace frame{
U rmask[48][6][256],lmask[48][6][256];
inline U transform(U x,U table[6][256]){
  return table[0][x&255]|table[1][(x>>8)&255]|table[2][(x>>16)&255]|table[3][(x>>24)&255]|table[4][(x>>32)&255]|table[5][(x>>40)&255];
}
inline U R(U x,int g){return transform(x,rmask[g]);}
inline U L(U x,int g){return transform(x,lmask[g]);}
void start(){
  init();
  for(int a=0;a<48;a++)for(int j=0;j<6;j++)for(int k=1;k<256;k++){
    int t=j*8+top(k);
    rmask[a][j][k]=rmask[a][j][k&(k-1)]|bit(pr[t][a]);
    lmask[a][j][k]=lmask[a][j][k&(k-1)]|bit(pr[a][t]);
  }
}
U normalize(U x){
   U y=ALL;
   for(U w=x;w;w&=w-1)y=min(y,R(x,inv[top(w)]));
   return y;
}
bool minimal(U x,bool left){
   if(normalize(x)!=x)return false;
   if(left)for(int h=1;h<48;h++)if(normalize(L(x,h))<x)return false;
   return true;
}
vector<U> shapes(int k,bool left){
    vector<U> V;
    long long all=0;
    for(U b=bit(k-1)-1;b<=ALL/2;){
       U m=1|(b<<1);
       U e=b&-b,a=b+e;
       b=a+(((a^b)/e)>>2);
       if(!minimal(m,left))continue;
       V.push_back(m);
    }
    return V;
}
struct Piece:Block{
    U all=0,stab=0,alts[48]{},ok[48]{};
    int slotno[48]{};
    Piece(U m):Block(m){
       for(int h=0;h<48;h++){
           if(m==slot[h])stab|=bit(h);
           for(int j=0;j<=h;j++)if(slot[j]==slot[h]){
              slotno[h]=j;if(j==h)all|=bit(j);alts[j]|=bit(h);break;
           }
           U bad=0;
           for(U x=slot[h];x;x&=x-1)bad|=by[top(x)];
           ok[h]=ALL^bad;
       }
    }
    U findslot(U t)const{
       for(U x=by[top(t)]&all;x;x&=x-1)if(slot[top(x)]==t)return bit(top(x));
       return 0;
    }
};
struct Fill:Piece{
   map<U,vector<array<U,2>>> gaps;
   Fill(U m):Piece(m){}
   void rec(U r,int k,U options,U x){
     if(!k){
        gaps[normalize(r)].push_back({x,r});
        return;
     }
     for(;pop(options)>=k;options&=options-1){
        int t=top(options);
        rec(r^slot[t],k-1,options&ok[t],x|bit(t));
     }
   }
   void forced(int k){rec(ALL^m,k-1,all&ok[0],1);}
};
}
