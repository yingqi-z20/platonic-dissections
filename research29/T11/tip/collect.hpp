// Multi-source augmenting forests: each wave visits any slot at most once.
// Paths of one wave are disjoint. The final unsuccessful wave reaches
// precisely all positions reachable from non-outlet B vacancies.
    int wave(bool ordinary=false){
        int side0=ordinary?(count(0)>count(1)):1;
        rolltag();int n=0;
        for(auto a:holes[side0])if(ordinary||!socket[a]){
            tag[a]=stamp;que[n]=a;par[n++]=-1;
        }
        int sources=n,done=0;
        if(!n)return 0;
        auto alive=[&](int i){
            int j=i;
            while(j>=0&&que[j]>=0)j=par[j];
            if(j<0)return true;
            for(;i!=j;i=par[i])que[i]=-1;
            return false;
        };
        for(int i=0;i<n&&done<sources;i++){
            int a=que[i];if(a<0)continue;
            for(int j=0;j<deg(a);j++){
                int b=neighbor(a,j);if(b<0)continue;
                int c=mate[b];if(c==OFF||(c>=0&&tag[c]==stamp))continue;
                if((ordinary&&c<OFF)||(!ordinary&&c>=0&&socket[c])){
                    if(!alive(i))break;
                    if(c<OFF)delfree(b);
                    else{tag[c]=stamp;addfree(c);}
                    for(int l=i;l>=0;l=par[l]){
                        int v=que[l],z=mate[v];
                        if(freep(v))delfree(v);
                        mate[v]=b;mate[b]=v;b=z;que[l]=-1;
                    }
                    done++;break;
                }
                if(c<0)continue;
                tag[c]=stamp;que[n]=c;par[n++]=i;
            }
        }
        visited=n;return done;
    }
    int visited=0;
    void gather(){
        commit();for(auto&s:hard)while(!s.empty())changeH(s.back(),false);
        if(que.size()<mate.size()){que.resize(mate.size());par.resize(que.size());}
        int phase=0;
        for(bool full:{true,false}){
            while(full?(count(0)&&count(1)):left()){
                int added=wave(full);
                cerr<<"round "<<phase++<<" ordinary "<<full<<" reached "<<visited<<" added "<<added
                    <<" free "<<count(0)<<" "<<count(1)<<" to route "<<left()<<" t "<<sec()<<endl;
                if(!added)break;
            }
        }
    }
