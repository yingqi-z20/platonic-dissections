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
       state[f]=v;geoq.push_back(f);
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
         for(int p:requiredby[f]){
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
