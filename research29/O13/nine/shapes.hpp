#pragma once
#include "../ten/start.hpp"
using namespace ten;
namespace nine {
using Flag=__uint128_t;
Flag tag(int i){return Flag(1)<<i;}
struct Match {
    vector<W> options;
    map<W,Flag> num;
    unordered_map<W,Flag> table;
    map<W,Flag> word;
    Match(){
       auto raw=shapes(3);
       assert(raw.size()<=128);
       for(int i=0;i<int(raw.size());i++){
           W b=raw[i];
           num[b]=tag(i);
           Piece v(b);
           for(W p=v.all;p;p&=p-1){
              W r=v.mask[top(p)];
              options.push_back(r);
              word[r]=tag(i);
              for(W q=p&(p-1);q;q&=q-1){
                  W s=v.mask[top(q)];
                  if(!(r&s))table[r|s]|=tag(i);
              }
           }
       }
       sort(options.begin(),options.end());
       assert(options.size()==2024&&word.size()==2024);
    }
    Flag covers(W a)const{
       Flag out=0;
       for(int h=1;h<24;h++){
          W s=R(a,h);
          if(a&s)continue;
          auto it=table.find(H^(a|s));
          if(it!=table.end())out|=it->second;
       }
       return out;
    }
};
struct Test:Signs{
   Test(int mode):Signs(mode){}
   static bool zero(const Action&d,W a,W b) {
       Mat m=d.R[0];
       for(W x:{a,b})for(;x;x&=x-1)for(int i=0;i<d.d;i++)for(int j=0;j<d.d;j++)m[i][j]+=d.R[top(x)][i][j];
       if(d.d==2)return m[0][0]*m[1][1]==m[1][0]*m[0][1];
       int det=0;
       for(int k=0;k<3;k++){
           int i=(k+1)%3,j=(k+2)%3;
           det+=m[0][k]*(m[1][i]*m[2][j]-m[1][j]*m[2][i]);
       }
       return det==0;
   }
   bool slow(W x,W y)const{
       return zero(natural,x,y)||(mode==0&&zero(plane,x,y)&&zero(other,x,y));
   }
};
struct Pick{W b;Flag mask;};
struct Plan {
   string key;
   int x,y,z,a,b,c;
   Plan(string k,int x,int y,int z,int a,int b,int c):key(k),x(x),y(y),z(z),a(a),b(b),c(c){}
   vector<int>sym;
   long long all=0,viable=0,kept=0;
   ofstream out;
   unordered_map<W,vector<Pick>> holes;
   void make(const Match&db,string prefix){
      if(key[0]=='l')sym=fixSum();
      if(prefix!="-")out.open(prefix+key+".in");
      auto Y=sub(allowed(b),y),Z=sub(allowed(c),z);
      for(W t:db.options)for(W s:Y){
          W w=0;
          for(W v=t;v;v&=v-1)w|=L(s,top(v));
          if(pop(w)!=3*y)continue;
          for(W p:Z)if(!(p&w))holes[p|w].push_back({t,db.word.at(t)});
      }
      for(auto&[v,h]:holes){
         sort(h.begin(),h.end(),[](auto&a,auto&b){return a.b<b.b;});
         h.erase(unique(h.begin(),h.end(),[](auto&a,auto&b){return a.b==b.b;}),h.end());
      }
   }
   void add(W A,Flag cap,const W*slot,W along,const Test&test,bool minA,const vector<int>&stab){
      if(!sym.empty()&&!minA)return;
      if(!x&&(A&R(A,along)))return;
      vector<W> use;
      auto offer=[&](W d){
         auto it=holes.find(d);
         if(it==holes.end())return;
         for(auto&v:it->second)if(cap&v.mask)use.push_back(v.b);
      };
      if(!x)offer(H);
      else{
        W mask=allowed(a);
        for(W p=mask;p;p&=p-1){
           W r=slot[top(p)];
           if(x==1)offer(H^r);
           else for(W q=p&(p-1);q;q&=q-1){
             W s=slot[top(q)];
             if(!(r&s))offer(H^(r|s));
           }
        }
      }
      if(use.empty())return;
      sort(use.begin(),use.end());
      use.erase(unique(use.begin(),use.end()),use.end());
      for(W B:use){
         all++;
         if(!sym.empty()&&any_of(stab.begin(),stab.end(),[&](int h){return twist(B,h)<B;}))continue;
         viable++;
         if(!test.slow(A,B))continue;
         kept++;
         if(out.is_open())out<<lift(A)<<" "<<lift(B)<<" 1\n";
      }
   }
};
vector<Plan> makePlans(){
   vector<Plan> v;
   auto f=[&](string key,int x,int y,int z,int a,int b,int c){v.emplace_back(key,x,y,z,a,b,c);};
   f("l0",0,6,6,0,-1,-2);
   f("l1",0,7,3,0,-1,-2);
   f("l2",0,8,0,0,-1,0);
   f("l3",1,5,0,-1,-2,0);
   f("l4",2,0,6,-1,0,-2);
   f("l5",2,2,0,-1,-2,0);
   for(int i=0;i<2;i++){
      int x=i?2:1,y=i?1:4;
      string k=i?"t":"u";
      f(k+"0",x,y,3,0,2,4);
      f(k+"1",x,y,3,0,1,2);
      f(k+"2",x,y,3,0,2,1);
      f(k+"3",x,y,3,2,0,1);
   }
   f("bo",2,2,0,0,1,0);
   f("ba",2,2,0,0,2,0);
   return v;
}
}
