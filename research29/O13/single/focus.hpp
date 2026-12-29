#include "tight.hpp"
bool reports=false;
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
#include "edge.hpp"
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
   Bucket(const Problem&b,int d,int cut,int limit,int k, const Sgn &base, const vector<int>&ids, const vector<Cap>&caps,const vector<Grammar>&all,const vector<int>&incoming,const Cone *given=nullptr):Signs(b,k),b(b){
      basecone=given;
      high=base;
      for(int i:ids){
         auto &rows=cuts[i];
         for(auto &clause:caps[i].distinct){
            rows.emplace_back();
            for(auto &f:clause)rows.back().push_back(form(f));
         }
      }
      vector<F> pts{{}};
      vector<int>level{0};
      vector<int>K;
      for(int h=0;h<48;h++)if(G[h][0]==1)K.push_back(h);
      assert(K.size()==8);
      map<F,int> orbit{{F{},0}};
      // Coordinates of t have been doubled.
      auto insert=[&](const F&z,int h){
          if(orbit.count(z))return;
          int u=pts.size();pts.push_back(z);level.push_back(h);
          for(int g:K)orbit.emplace(mapF(g,z),u);
      };
      int boost=max(0,d-3);
      for(int a=0;a<3;a++)for(int j=a;j<3;j++)for(int h:K){
          if(j==a && !h)continue;
          F delta=add(b.t[a],mapF(inv[h],b.t[j]),-1);
          auto L=fg(delta);
          for(int w=0;w<4;w++)for(int mask=0;mask<16;mask++){
              if(mask>>w&1)continue;
              Forms z{};
              bool ok=true;
              for(int q=0;q<4;q++)if(q!=w){
                 if(mask>>q&1){
                    if(mx(L[q])<=0)ok=false;
                    z[q]=L[q];
                 }else if(mn(L[q])>=0&&mx(L[q])>0)ok=false;
              }
              if(!ok)continue;
              F pt{};
              for(int c=0;c<k;c++){
                 z[w][c]=z[w^1][c]+z[w^2][c]-z[w^3][c];
                 pt[c]={(-z[0][c]-z[3][c])/2,(z[0][c]-z[1][c])/2,(z[0][c]-z[2][c])/2};
              }
              F y=add(pt,delta);
              if(outside(pt)||outside(y))continue;
              insert(pt,boost);insert(y,boost);insert(add(pt,b.t[a]),boost);
          }
      }
      // Further offsets on the axis and on the four edges.
      // The K-orbit of any edge reaches the other three.
      set<Sgn> depths;
      for(int a=0;a<3;a++)for(int h=0;h<48;h++)for(auto &v:shell[a][h]){
         if(mx(v)>0)depths.insert(v);
      }
      for(auto &v:depths)for(int w=1;w<=3;w++){
          F pt{};
          for(int j=0;j<k;j++){
            pt[j][0]=w==1?-v[j]:-v[j]/2;
            if(w==3)pt[j][1]=v[j]/2;
          }
          insert(pt,boost);
      }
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
      status.resize(inc.size(),-1);seen.resize(node.size()); prepare();ordervars();
   }
   vector<vector<int>> linked,requiredby,infer[2];
   vector<int> reached,geoq;
   vector<char> active;
   vector<signed char> state;
   void prepare(){
     linked.resize(forms.size());requiredby.resize(forms.size());
     for(int v=0;v<int(cond.size());v++)for(int f:cond[v])linked[f].push_back(v);
     for(int p=0;p<int(req.size());p++)for(int f:req[p])if(f>=0)requiredby[f].push_back(p);
     state.resize(forms.size());active.resize(node.size());reached.resize(node.size());
     for(int a=0;a<2;a++)infer[a].resize(forms.size());
   }
   bool bound(int f,bool v){
       if(state[f]>=0)return state[f]==int(v);
       state[f]=v;storage.push_back(f);geoq.push_back(f);
       return true;
   }
   bool apply(int f){
      bool val=state[f];
      auto&list=infer[val][f];
      if(list.empty()){
         Sgn u=forms[f]; if(!val)for(int&x:u)x=-x;
         for(int j=0;j<int(forms.size());j++){
            if(j==f)continue;
            Sgn w=forms[j];
            if(badpair(u,w,k)){list.push_back(-j-1); continue;}
            for(int&x:w)x=-x;
            if(badpair(u,w,k)||u==forms[j])list.push_back(j+1);
         }
         list.push_back(0);
      }
      for(int j:list)if(j&&!bound(abs(j)-1,j>0))return false;
      if(!val){
         for(int r:linked[f])if(!setval(r,0))return false;
      }else{
         storage.push_back(-f-1);for(int p:requiredby[f]){
            reached[p]++;
            if(reached[p]==int(req[p].size()))active[p]=1;
            if(reached[p]>=int(req[p].size())-1&&!seen[p]){seen[p]=1;queue.push_back(p);}
         }
      }
      return true;
   }
   bool vacancy(int p){
       if(active[p])return false;
       if(reached[p]+1==int(req[p].size()))for(int f:req[p]){
           if(f<0)return true;
           if(state[f]!=1)return bound(f,false);
       }
       return true;
   }
   bool shared(const Grammar&t,int p,U some,U every){
       for(U w=every;w;w&=w-1){
          U s=bit(top(w));int prev=-1;
          for(auto e:node[p].ports)if(status[e.r]<0&&t.bitno[e.code]==s){
             if(cond[e.r].empty()){ prev=-1;break; }
             if(prev<0||cond[prev].size()>cond[e.r].size())prev=e.r;
          }
          if(prev<0)continue;
          for(int f:cond[prev])if(state[f]<0){
             bool agree=true;
             for(auto e:node[p].ports)if(status[e.r]<0&&t.bitno[e.code]==s){
                auto &C=cond[e.r];
                if(find(C.begin(),C.end(),f)==C.end()){agree=false;break;}
             }
             if(agree&&!bound(f,true))return false;
          }
       }
       return true;
   }
   bool setval(int r,int v){
      if(status[r]>=0)return status[r]==v;
      status[r]=v;trail.push_back(r); if(v)for(int f:cond[r])if(!bound(f,true))return false;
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
      if(!must&&may==t.full)return true;
      U some=0,every=t.full;
      for(U S:t.states)if(!(S&~may)&&!(must&~S)){
         some|=S;every&=S;
         if(some==may&&every==must)break;
      }
      if(!must&&!active[p]){every=0;if(!some&&!vacancy(p))return false;}
      else if(!some)return false;
      if(!shared(t,p,some,every&twice&~must))return false; U forbid=(may&~some)|must;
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
   int d_child=5,c_child=168,n_child=4600,depth_child=54,budget_child=120,allow=4,attempts=0;
   bool polish(const Grammar&t,Cone &cone){
      if(basecone||attempts>=allow)return true;
      ++attempts;
      cone.shrink();
      vector<int> ids{0};
      vector<Grammar>ts{t};
      vector<Cap> c; c.emplace_back(*this,t);
      Bucket child(b,d_child,c_child,n_child,k,high,ids,c,ts,ids,&cone);
      bool f=child.test(t,depth_child,budget_child,0);
      if(reports)cerr<<"ref "<<attempts<<" "<<cone.k<<" "<<cone.rays.size()<<" "<<child.node.size()<<" "<<child.inc.size()<<" "<<child.forms.size()<<" "<<child.work<<" "<<f<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
      return f;
   }
   vector<int> trail,storage;
   int work;
   struct Mark { int rows,vars; };
   Mark pos()const{return {int(trail.size()),int(storage.size())};}
   void rollback(Mark m){
       while(int(trail.size())>m.rows){
          status[trail.back()]=-1;trail.pop_back();
       }
       while(int(storage.size())>m.vars){
          int n=storage.back();storage.pop_back();
          if(n<0){
             for(int p:requiredby[-n-1]){
                 reached[p]--;active[p]=node[p].required||(reached[p]==int(req[p].size()));
             }
          }else state[n]=-1;
       }
       for(int p:queue)seen[p]=false;
       queue.clear();geoq.clear();
   }
   vector<int> weight,perm;
   void ordervars(){
       weight.resize(forms.size());perm.resize(forms.size());
       iota(perm.begin(),perm.end(),0);
       for(int v=0;v<int(cond.size());v++){
          int p=inc[v].front();
          for(int f:cond[v])weight[f]+=p<=2?1024:(p<120?15:1);
       }
       for(int f:perm){
          int num=0;for(int j=0;j<k;j++)num+=forms[f][j]!=0;
          weight[f]=weight[f]*5/(num+1);
       }
       sort(perm.begin(),perm.end(),[&](int a,int b){return weight[a]!=weight[b]?weight[a]>weight[b]:a<b;});
   }
   bool dfs(const Grammar&t,int depth,int budget,int next){
       ++work;
       while(next<int(node.size())||!queue.empty()||!geoq.empty()){
          if(!geoq.empty()){
             int f=geoq.back();geoq.pop_back();if(!apply(f))return false;
             continue;
          }
          int p;
          if(!queue.empty()){
             p=queue.back();queue.pop_back();seen[p]=0;
          }else p=next++;
          if(!revise(t,p))return false;
       }
       Cone cone=basecone?*basecone:Cone(k);
       for(int x:storage) if(x>=0 && !cone.cut(forms[x],state[x]))return false;
       for(int x:perm) if(state[x]<0){
           int v=cone.known(forms[x]);if(v>=0&&!bound(x,v))return false;
       }
       if(!geoq.empty())return dfs(t,depth,budget,next);
       int pick=-1,best=0;
       for(auto &clause:*clauses){
          int ready=0,open=0,last=-1;
          for(int j:clause){
             if(state[j]==1){ready=1;break;}
             if(state[j]==-1){open++;last=j;}
          }
          if(ready)continue;
          if(!open)return false;
          if(open==1)return bound(last,true)&&dfs(t,depth,budget,next);
          pick=last;best=10000000;
       }
       if(depth<=0||work>=budget)return true;
       for(int f:perm)if(state[f]<0){
           int value=0;
           for(int r:linked[f])if(status[r]<0){
               int p=inc[r].front();
               value+=p<3?1024:(p<92?12:1);
           }
           if(value>best)best=value,pick=f;
           if(best>2000)break;
       }
       if(pick<0)return polish(t,cone);
       Mark m=pos();
       for(int b=0;b<2;b++){
           if(bound(pick,b)&&dfs(t,depth-1,budget,next))return true;
           rollback(m);
       }
       return false;
   }
   map<int,vector<vector<int>>> cuts;
   const vector<vector<int>>*clauses;
   bool test(const Grammar&t,int depth,int budget,int id){
      clauses=&cuts.at(id);
      fill(status.begin(),status.end(),-1);fill(seen.begin(),seen.end(),0);
      queue.clear();geoq.clear();storage.clear();trail.clear();work=0;
      fill(state.begin(),state.end(),-1);fill(reached.begin(),reached.end(),0);
      for(int i=0;i<int(node.size());i++)active[i]=node[i].required;
      if(!setval(seed,1))return false;
      return dfs(t,depth,budget,0);
   }
};
