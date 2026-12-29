    set<int> kept;
    set<int> visited;
    void explain(int p,int before,int v=-1){
        if(p<0)return;
        kept.insert(p);
        auto &row=rows[p];
        auto prior=[&](int u){
            if(u<0)return 0;
            if(u==v)return 1-cols[u].val;
            return cols[u].time>=0&&cols[u].time<before?cols[u].val:-1;
        };
        auto select=[&](int u){
            if(u<0||u==v||!visited.insert(u).second)return;
            assert(prior(u)>=0);
            const Var&x=cols[u];
            explain(x.why,x.time,u);
        };
        int must[9],cost[9]{};
        int may=0;
        for(int j=0;j<9;j++){
            must[j]=-1;
            for(int a=0;a<sizeSlot[j];a++){
                int u=row.cols[baseSlot[j]+a];
                int val=prior(u);
                if(val==0){
                    if(u>=0&&u!=v&&cols[u].why>=0)cost[j]++;
                    continue;
                }
                may|=1<<j;
                if(val==1){
                    if(must[j]>=0){select(u);select(must[j]);return;}
                    must[j]=u;
                }
            }
        }
        int blocked=0;
        for(int m:states[rowpos[p].id]){
            if(m&blocked)continue;
            int t=1000,jj=-1,need=-1;
            for(int j=0;j<9;j++){
                if(m>>j&1){
                    if(!(may>>j&1)&&cost[j]<t){t=cost[j];jj=j;}
                }else if(must[j]>=0)need=must[j];
            }
            if(need>=0&&(t>0||need==v)){select(need);continue;}
            assert(jj>=0);
            blocked|=1<<jj;
            for(int a=0;a<sizeSlot[jj];a++)select(row.cols[baseSlot[jj]+a]);
        }
    }
