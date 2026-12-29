struct Auction:Drive {
    static constexpr int INF=100000000;
    vector<int> price;
    long long steps=0;
    // Reverse distances from free slots on side 1-k. Any unreachable
    // position has no alternating path to a free slot.
    int update(int k){
        int t=0;
        fill(price.begin(),price.end(),INF);
        for(int b:holes[k^1].a){price[b]=0;q[t++]=b;}
        for(int i=0;i<t;i++){
            int b=q[i];int next=price[b]+1;auto &z=adj[b];
            for(int j=0;j<z.n;j++){
                int a=z.dst[j],c=mate[a];
                if(c>=0 && price[c]==INF){
                    price[c]=next;q[t++]=c;
                }
            }
        }
        return t;
    }
    int sweep(int k,int cap){
        int worst=0;
        for(int j=count(k)-1;j>=0&&count(1-k);j--){
            int root=holes[k].a[j],a=root;
            while(true){
                int low=INF,hi=INF,b=-1;
                steps++;
                auto &z=adj[a];
                for(int i=0;i<z.n;i++){
                    int v=z.dst[i];if(mate[v]==OFF)continue;
                    int p=price[v];
                    if(p<low){hi=low;low=p;b=v;}else if(p<hi)hi=p;
                }
                if(low>=cap){
                    if(root!=a){holes[k].del(root);holes[k].ins(a);}
                    break;
                }
                worst=max(worst,low);
                int t=mate[b];
                mate[a]=b;mate[b]=a;
                price[b]=min(hi+1,INF);
                if(t==FREE){
                    holes[k].del(root);holes[1-k].del(b);break;
                }
                mate[t]=FREE;a=t;
            }
        }
        return worst;
    }
    void exact(bool verbose=true,int from=-1,int ceiling=INF){
        double start=double(clock())/CLOCKS_PER_SEC;
        if(price.size()!=mate.size())price.resize(mate.size());
        int k=from<0?count(0)>count(1):from;
        fill(price.begin(),price.end(),1);
        for(int b:holes[k^1].a)price[b]=0;
        steps=0;
        int cap=9;
        for(int j=0;count(0)&&count(1);j++){
            int reach=-1;
            if(j>=1){
                reach=update(k);
                int eligible=0,dist=0;
                for(int a:holes[k].a){
                    auto &z=adj[a];int low=INF;
                    for(int i=0;i<z.n;i++)low=min(low,price[z.dst[i]]);
                    if(low<INF){eligible++;dist=max(dist,low);}
                }
                if(verbose)cerr<<"reach "<<reach<<" active "<<eligible<<" max distance "<<dist<<"\n";
                if(eligible==0)break;
                cap=min(max(18+j*5,dist+8),2000000);
            }
            int worst=sweep(k,cap);
            if(verbose)cerr<<"auction "<<j<<" cap "<<cap<<" max "<<worst<<" steps "<<steps<<" free "<<count(0)<<" "<<count(1)<<" t "<<double(clock())/CLOCKS_PER_SEC-start<<"\n";
            if(cap>=ceiling)break;
            cap=min(max(cap+70,cap*2),1000000);
        }
    }
};
