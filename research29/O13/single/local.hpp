// Lift q to the eight positions kp+q with k e1=e1.
// A physical variable has key (quotient number, h k).
struct Lift {
  Bucket &net;
  const Grammar &t;
  vector<signed char> &value;
  vector<int> changes,todo;
  vector<signed char> &pending;
  int &fuel;
  int cap;
  int id(Edge e,int k)const {
      int g=pr[e.code%48][k];
      return 8*e.r+net.localid[g];
  }
  int read(Edge e,int k)const{
     if(net.status[e.r]>=0)return net.status[e.r];
     return value[id(e,k)];
  }
  bool set(Edge e,int k,int v){
      int r=read(e,k);
      if(r>=0)return r==v;
      int x=id(e,k);changes.push_back(x);
      value[x]=v;
      int g=pr[e.code%48][k];
      for(int p:net.inc[e.r]){
        for(Edge m:net.node[p].ports)if(m.r==e.r){
           int a=pr[inv[m.code%48]][g];
           assert(G[a][0]==1);
           int key=8*p+net.localid[a];
           if(!pending[key]){
             pending[key]=1;
             todo.push_back(key);
           }
        }
      }
      return true;
  }
  bool step(int p,int k){
     const auto&L=net.node[p].ports;
     U must=0,may=0,twice=0;
     for(Edge e:L){
        int r=read(e,k);
        if(!r)continue;
        U b=t.bitno[e.code];
        if(r==1){if(must&b)return false;must|=b;}
        twice|=may&b;may|=b;
     }
     if(!must&&may==t.full)return true;
     U some=0,every=t.full;
     for(U w:t.states)if(!(w&~may)&&!(must&~w)){
        some|=w;every&=w;
        if(some==may&&every==must)break;
     }
     if(!must&&!net.active[p])every=0;
     else if(!some)return false;
     U forbid=(may&~some)|must,only=every&~twice&~must;
     for(Edge e:L)if(read(e,k)<0){
        U b=t.bitno[e.code];
        if((b&forbid)&&!set(e,k,0))return false;
        if((b&only)&&!set(e,k,1))return false;
     }
     return true;
  }
  void restore(int n){
     while(int(changes.size())>n){value[changes.back()]=-1;changes.pop_back();}
     for(int x:todo)pending[x]=0;
     todo.clear();
  }
  bool dfs(int depth){
      if(fuel<=0)return true;
      --fuel;
      while(!todo.empty()){
         int x=todo.back();todo.pop_back();pending[x]=0;
         if(!step(x/8,net.stabilizer[x%8]))return false;
      }
      if(depth<=0||fuel<=0)return true;
      int best=100,at=-1,where=-1,first=-1;
      int ns=0;
      // A short prefix is enough for choosing a case split. All touched sites are still propagated.
      for(int p=0;p<int(net.node.size())&&p<cap&&best>2;++p){
         for(int k:net.stabilizer){
            if(best==2)break;
            U covered=0,may=0;
            int scores[48]={};
            const auto&L=net.node[p].ports;
            for(Edge e:L){
               int r=read(e,k);
               if(r==1){covered|=t.cell[e.code];}
               if(r!=0)may|=t.bitno[e.code];
            }
            if(!covered&&!net.active[p])continue;
            if(covered==ALL)continue;
            if(!covered&&may==t.full)continue;
            if(!covered&&ns>4)continue;
            U vacant=ALL^covered;
            for(Edge e:L)if(read(e,k)<0&&!(t.cell[e.code]&covered)){
               for(U w=t.cell[e.code];w;w&=w-1)++scores[top(w)];
            }
            for(U w=vacant;w;w&=w-1){
               int g=top(w);
               if(!scores[g])return false;
               if(scores[g]<best){best=scores[g];at=p;where=k;first=g;}
            }
            if(++ns>30&&at>=0)break;
         }
         if(ns>30&&at>=0)break;
      }
      if(at<0)return true;
      U covered=0;
      for(Edge e:net.node[at].ports)if(read(e,where)>0)covered|=t.cell[e.code];
      int mark=changes.size();
      for(Edge e:net.node[at].ports)if(read(e,where)<0&&(t.cell[e.code]&bit(first))&&!(t.cell[e.code]&covered)){
          if(set(e,where,1)&&dfs(depth-1))return true;
          restore(mark);
      }
      return false;
  }
};
bool lifting(const Grammar&t){
   if(probes<=0)return true;
   if(lifted.empty()){
        lifted.resize(inc.size()*8,-1);pending_position.resize(node.size()*8);
        for(int h=0;h<48;++h){
            int pos=0;
            for(int j=0;j<h;++j)pos+=G[j][0]==G[h][0];
            localid[h]=pos;
            if(G[h][0]==1)stabilizer[pos]=h;
        }
   }
   Lift s{*this,t,lifted,{},{},pending_position,probes,120};
   bool result=s.dfs(16);
   s.restore(0);
   return result;
}
