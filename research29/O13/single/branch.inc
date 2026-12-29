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
       if(depth<=0||work>=budget)return true;
       int pick=-1,best=0;
       for(int f:perm)if(state[f]<0){
           int value=0;
           for(int r:linked[f])if(status[r]<0){
               int p=inc[r].front();
               value+=p<3?1024:(p<92?12:1);
           }
           if(value>best)best=value,pick=f;
           if(best>2000)break;
       }
       if(pick<0)return true;
       Mark m=pos();
       for(int b=0;b<2;b++){
           if(bound(pick,b)&&dfs(t,depth-1,budget,next))return true;
           rollback(m);
       }
       return false;
   }
   bool test(const Grammar&t,int depth,int budget){
      fill(status.begin(),status.end(),-1);fill(seen.begin(),seen.end(),0);
      queue.clear();geoq.clear();storage.clear();trail.clear();work=0;
      fill(state.begin(),state.end(),-1);fill(reached.begin(),reached.end(),0);
      for(int i=0;i<int(node.size());i++)active[i]=node[i].required;
      if(!setval(seed,1))return false;
      return dfs(t,depth,budget,0);
   }
