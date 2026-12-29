#pragma once
#include "probe.hpp"
#include <ctime>
#include <fstream>
#include <memory>
namespace singles {
const Block *cached(U m) {
   static map<U,Block> table;
   return &table.try_emplace(m,m).first->second;
}
struct Duplex{
    const Block *z[2];
    static constexpr int c=0;
    Duplex(Seq s):z{cached(s[0]),cached(s[1])}{
       assert(!(s[0]&~ALL)&&!(s[1]&~ALL)&&s[2]==1);
    }
    struct Trial{
       const Duplex&t;
       const Seq&can,&must;
       bool full;
       int budget=600;
       bool ok=false;
       Seq some{},every{ALL,ALL,ALL};
       bool add(Seq take,U occ){
           if(--budget<0)return true;
           U avail=ALL^occ,gap=avail&~can[2];
           if(!gap){
              ok=true;
              if(!full)return true;
              // Taking all remaining singletons works. Any one additional
              // disjoint block is also possible in its place.
              U forced=avail;
              for(int i=0;i<2;i++){
                 some[i]|=take[i];every[i]&=take[i];
                 for(U w=can[i]&~some[i];w;w&=w-1){
                    int h=top(w);
                    if(!(t.z[i]->slot[h]&occ))some[i]|=bit(h);
                 }
                 for(U w=can[i];w;w&=w-1){
                    U x=t.z[i]->slot[top(w)];
                    if(!(x&occ))forced&=~x;
                 }
              }
              some[2]|=avail|must[2];every[2]&=forced|must[2];
              return some==can&&every==must;
           }
           int j=top(gap);
           for(int i=0;i<2;i++)
              for(U w=can[i]&t.z[i]->by[j];w;w&=w-1){
                  int h=top(w);
                  U x=t.z[i]->slot[h];
                  if(x&occ)continue;
                  take[i]|=bit(h);
                  if(add(take,occ|x))return true;
                  take[i]^=bit(h);
              }
           return false;
       }
       bool run(){
          for(int i=0;i<3;i++)if(must[i]&~can[i])return false;
          U occ=must[2];
          for(int i=0;i<2;i++)for(U p=must[i];p;p&=p-1){
             U m=t.z[i]->slot[top(p)];
             if(m&occ)return false;
             occ|=m;
          }
          return add(must,occ);
       }
    };
    bool possible(const Seq&x,const Seq&y)const{
        Trial r{*this,x,y,false};
        return r.run();
    }
    bool support(Seq&x,Seq&y,bool required)const{
        Trial r{*this,x,y,true};
        if(r.run())return true;
        if(!required&&y==Seq{})r.every={};
        else if(!r.ok)return false;
        x=r.some;y=r.every;
        return true;
    }
};
}
