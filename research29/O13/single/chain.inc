      // Probes along the remaining slots of the H-orbit.
      {
        const Grammar&t=all.at(incoming.at(ids[0]));
        vector<int> way[3];
        for(int i:{1,2}){
           U must=t.full,other=0;
           for(U w:t.states)if(w&t.bitno[48*i]){
              must&=w; other|=w;
           }
           assert(other);
           must &= ~t.bitno[48*i];
           for(int h=1;h<48;h++)if(must&t.bitno[48*i+h])way[i].push_back(h);
           assert(way[i].size()==(i==1?8:3));
        }
        int rot[7]={};
        for(int h=47;h>=0;h--)rot[G[h][0]+3]=h;
        set<Key> added;
        vector<pair<Key,int>> frontier;
        auto put=[&](int a,const F&q,int step){
           if(int(pts.size())>=limit||added.count({a,q}))return;
           int h=rot[a+3];
           F z=mapF(inv[h],q);
           if(depth(z)*100>b.range*cut)return;
           for(int i=0;i<3;i++)if(outside(add(z,b.d[0][i][h])))return;
           added.emplace(a,q);
           frontier.push_back({{a,q},step});
           for(int i=0;i<3;i++){
               F u=add(z,b.d[0][i][h]);
               insert(u,d);
           }
        };
        put(1,F{},0);
        int basecount=pts.size();
        for(int n=0;n<int(frontier.size())&&int(pts.size())<limit;n++){
           auto [pair1,step]=frontier[n];
           if(step>=d)continue;
           auto [a,q]=pair1;
           for(int i:{1,2}){
              F v=add(q,b.t[i]);
              for(int h:way[i])put(act(h,a),add(mapF(h,v),b.t[i],-1),step+1);
           }
        }
      }
