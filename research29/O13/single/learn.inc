// One conditional test works on the eight *distinct* generic points k p,
// k in the stabilizer of e_1. Its temporary key is (r,hk), never r alone.
int trials=0,eliminated=0,hit=0;
int learnlimit=500, percall=170, propagate=350;
struct Local {
   const Bucket& b;
   const Grammar& t;
   // independent temporary assignments for the 8 possible h in each orbit
   unordered_map<int,unsigned char> lookup;
   vector<int> changed;
   explicit Local(const Bucket&b,const Grammar&t):b(b),t(t) {}
   int val(int r,int h)const{
      if(b.status[r]>=0)return b.status[r];
      auto it=lookup.find(48*r+h);
      return it==lookup.end()?-1:int(it->second);
   }
   bool impose(int r,int h,int truth){
      if(b.status[r]>=0)return b.status[r]==truth;
      int key=48*r+h;
      auto r0=lookup.emplace(key,truth);
      if(r0.second)changed.push_back(key);
      return r0.first->second==truth;
   }
   bool update(int p,int k0){
      assert(G[k0][0]==1);
      const auto& ports=b.node[p].ports;
      U may=0,must=0,twice=0;
      int n=0;
      int unset[144];
      for(int j=0;j<int(ports.size());j++){
         Edge e=ports[j];
         int x=val(e.r,pr[e.code%48][k0]);
         if(!x)continue;
         U bit=t.bitno[e.code];
         if(x>0){
            if(must&bit)return false;
            must|=bit;
         }else unset[n++]=j;
         twice|=may&bit;
         may|=bit;
      }
      U some=0,every=t.full;
      for(U w:t.states)if(!(w&~may)&&!(must&~w)){
         every&=w;some|=w;
         if(may==some&&must==every)break;
      }
      if(!must&&!b.active[p])every=0;
      else if(!some)return false;
      U ban=must|(may&~some);
      U force=every&~twice&~must;
      if(!ban&&!force)return true;
      for(int j=0;j<n;j++){
          Edge e=ports[unset[j]];
          U bit=t.bitno[e.code];
          if((ban|force)&bit){
             if(!impose(e.r,pr[e.code%48][k0],int(bool(force&bit))))return false;
          }
      }
      return true;
   }
   bool test(int r,int h,int truth){
      lookup.clear();changed.clear();
      if(!impose(r,h,truth))return false;
      for(int j=0;j<int(changed.size());j++){
         if(int(changed.size())>b.propagate)return true;
         int id=changed[j]/48,g=changed[j]%48;
         for(int p:b.inc[id]){
             for(auto e:b.node[p].ports)if(e.r==id){
                 int k0=pr[inv[e.code%48]][g];
                 if(!update(p,k0))return false;
             }
         }
      }
      return true;
   }
};
// Only apply to orbits having small local sets of alternative labels.
int trylocal(const Grammar&t){
    if(trials>=learnlimit)return 0;
    Local temp(*this,t);
    int last=trials;
    vector<pair<int,int>> candidates;
    int topn=min(4000,int(node.size()));
    for(int p=0;p<topn;p++){
       const auto& ports=node[p].ports;
       U may=0,forced=0,twice=0,three=0;
       bool needed=active[p];
       int open=0;
       for(auto e:ports)if(status[e.r]!=0){
          U bit=t.bitno[e.code];
          if(status[e.r]>0)forced|=bit;
          else open++;
          three|=twice&bit;twice|=may&bit;may|=bit;
       }
       if(!open||(!forced&&!needed))continue;
       U select=t.full;
       for(U w:t.states)if(!(w&~may)&&!(forced&~w)){
          select&=w;if(select==forced)break;
       }
       U hot=(select&~forced);
       for(auto e:ports)if(status[e.r]<0){
          U bit=t.bitno[e.code];
          int score=(bit&hot?0:72)+(bit&three?45:0)+(bit&twice?23:0)+open;
          if(score>151)continue;
          assert(e.r<44000000);
          candidates.emplace_back(score,48*e.r+e.code%48);
       }
       if(int(candidates.size())>9000)break;
    }
    sort(candidates.begin(),candidates.end());
    unordered_set<int> tried;
    for(auto [score,key]:candidates){
       int r=key/48,h=key%48;
       if(!tried.insert(r).second)continue;
       if(trials>=learnlimit||trials-last>=percall)break;
       trials++;
       if(!temp.test(r,h,1)){
          eliminated++;
          if(!setval(r,0))return -1;
          // queue the unit implications before attempting other trials
          return 1;
       }
    }
    return 0;
}
