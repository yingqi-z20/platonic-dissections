#include "front.hpp"
#include <ctime>
#include <limits>
#include <numeric>
using Key=pair<int,F>;
struct Grammar{
    Seq table;
    int slot[144];
    U bitno[144];
    vector<U> states;
    U full=0;
    int count=0;
    Grammar(const Seq&S):table(S){
        Patterns p{Table(S)};
        states=std::move(p.states);count=p.N;full=bit(count)-1;
        for(int i=0;i<3;i++)for(int h=0;h<48;h++){
            int j=i*48+h;slot[j]=p.c[i][h];bitno[j]=bit(slot[j]);
        }
    }
};
struct Edge{
   int r,code;
};
struct Node{
   vector<Edge> ports;
   bool required;
};
struct Bucket : Signs {
   const Problem&b;
   vector<Node> node;
   vector<vector<int>> inc;
   vector<int> order,queue;
   vector<signed char> status;
   vector<char> seen;
   int seed=-1;
   Bucket(const Problem&b,int d,int cut,int limit,int k):Signs(b,k),b(b){
      vector<F> pts{{}};
      vector<int>level{0};
      vector<int>K;
      for(int h=0;h<48;h++)if(G[h][0]==1)K.push_back(h);
      assert(K.size()==8);
      map<F,int> orbit{{F{},0}};
      map<Key,int> vars;
      Matrix helper(b,0,0);
      for(int p=0;p<int(pts.size());p++){
         const F q=pts[p];
         Node info{};
         Set4 need;
         bool maybe=site(q,need);
         info.required=p==0||(maybe&&need.empty())||helper.inside(q);
         if(!maybe)need={-1};
         req.push_back(need);
         Seq pool=p?b.pool(q):b.apex;
         for(int i=0;i<3;i++)for(U flags=pool[i];flags;flags&=flags-1){
            int h=top(flags);
            bool ok=true;
            if(p){
              for(int j=0;j<3;j++)if(zero(add(q,b.d[i][j][h]))&&!(b.apex[j]&bit(h)))ok=false;
            }
            if(!ok)continue;
            Key z{G[h][0],add(mapF(h,q),b.t[i],-1)};
            int v=inc.size();
            if(vars.count(z)&&vars.at(z)<0)continue;
            auto it=vars.emplace(z,v);
            if(it.second){
              Set4 c;
              if(!row(q,i,h,c)){it.first->second=-1; continue;}
              cond.push_back(c);
              inc.emplace_back();
              if(level[p]<d)for(int j=0;j<3;j++)if(j!=i){
                  F r=add(q,b.d[i][j][h]);
                  if(p&&depth(r)*100>b.range*cut)continue;
                  if(int(pts.size())>=limit||orbit.count(r))continue;
                  int u=pts.size();pts.push_back(r);level.push_back(level[p]+1);
                  for(int g:K)orbit.emplace(mapF(g,r),u);
              }
            }else v=it.first->second;
            if(!p){if(seed==-1)seed=v;assert(seed==v);}
            info.ports.push_back({v,48*i+h});
            if(inc[v].empty()||inc[v].back()!=p)inc[v].push_back(p);
         }
         node.push_back(std::move(info));
      }
      assert(seed>=0&&node[0].ports.size()==8);
      for(auto &L:inc)assert(L.size()<=3);
      status.resize(inc.size(),-1);seen.resize(node.size());
   }
   bool setval(int r,int v){
      if(status[r]>=0)return status[r]==v;
      status[r]=v;
      for(int p:inc[r])if(!seen[p]){seen[p]=1;queue.push_back(p);}
      return true;
   }
   bool revise(const Grammar&t,int p){
      Node&L=node[p];
      U must=0,may=0,twice=0;
      for(auto e:L.ports)if(status[e.r]!=0){
         U b=t.bitno[e.code];
         if(status[e.r]==1){
            if(must&b)return false;
            must|=b;
         }
         twice|=may&b;may|=b;
      }
      if(!must&&(may==t.full||(!may&&!L.required)))return true;
      U some=0,every=t.full;
      for(U S:t.states)if(!(S&~may)&&!(must&~S)){
         some|=S;every&=S;
         if(some==may&&every==must)break;
      }
      if(!must&&!L.required)every=0;
      else if(!some)return false;
      U forbid=(may&~some)|must;
      U only=every&~twice&~must;
      if(!forbid&&!only)return true;
      for(auto e:L.ports)if(status[e.r]<0){
         U a=t.bitno[e.code];
         if(a&forbid){
            if(!setval(e.r,0))return false;
         }else if(a&only){
            if(!setval(e.r,1))return false;
         }
      }
      return true;
   }
   bool test(const Grammar&t){
      fill(status.begin(),status.end(),-1);fill(seen.begin(),seen.end(),0);
      queue.clear();setval(seed,1);
      int next=0;
      while(next<int(node.size())||!queue.empty()){
          int p;
          if(!queue.empty()){
             p=queue.back();queue.pop_back();seen[p]=0;
          }else p=next++;
          if(!revise(t,p))return false;
      }
      return true;
   }
};
