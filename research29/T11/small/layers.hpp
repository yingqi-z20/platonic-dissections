    // Branch on target labels, maintaining their numbers of available sources.
    // All entries here use (integer part, ordered fractional-part permutation).
    struct VerifyLayers {
        static constexpr int M=286*24;
        int targets[M][11],supply[M][11],degree[M],remaining[M],ban[M],picked[M],used[M];
        int order[M],invOrder[M],work,limit,n,sourceCount,freeCount,depth;
        int put(int t){
            int i=invOrder[t];int last=order[--freeCount];
            order[i]=last;invOrder[last]=i;
            order[freeCount]=t;invOrder[t]=freeCount;
            return i;
        }
        void add(int y){
            assert(!ban[y]);picked[depth++]=y;
            for(int t:targets[y]){
                assert(!used[t]);used[t]=1;
                put(t);
                for(int j=0;j<degree[t];j++){
                    int z=supply[t][j];
                    if(!ban[z]++)for(int u:targets[z])--remaining[u];
                }
            }
        }
        void undo(int y){
            assert(picked[depth-1]==y);depth--;
            for(int j=10;j>=0;j--){
                int t=targets[y][j];
                assert(used[t]&&order[freeCount]==t);used[t]=0;
                ++freeCount;
                for(int k=0;k<degree[t];k++){
                    int z=supply[t][k];
                    if(!--ban[z])for(int u:targets[z])++remaining[u];
                }
            }
        }
        bool dfs(){
            if(!freeCount)return true;
            if(++work>limit)return true;
            int best=12,t=-1;
            for(int i=0;i<freeCount;i++){
                int v=order[i];
                if(!remaining[v])return false;
                if(remaining[v]<best){best=remaining[v];t=v;if(best==1)break;}
            }
            assert(t>=0);
            for(int j=0;j<degree[t];j++){
                int y=supply[t][j];if(ban[y])continue;
                add(y);if(dfs())return true;
                undo(y);
            }
            return false;
        }
        bool check(Quick &q,int N,int lim){
            auto T=layer(N),S=layer(N-q.d);
            n=T.size()*24;sourceCount=S.size()*24;
            assert(n<=M&&sourceCount<=M);
            fill(degree,degree+n,0);fill(used,used+n,0);fill(ban,ban+sourceCount,0);
            for(int i=0;i<(int)S.size();i++)for(int j=0;j<11;j++){
                int w=q.historyW[j],p=q.historyG[j];
                P x=mapto(p,S[i]);for(int k=0;k<4;k++)x[k]+=q.W[w][k];
                int a=24*id(T,x);
                for(int g=0;g<24;g++){
                    int t=a+q.labs.mul[p][g],y=i*24+g;
                    assert(degree[t]<11);
                    targets[y][j]=t;supply[t][degree[t]++]=y;
                }
            }
            iota(order,order+n,0);iota(invOrder,invOrder+n,0);
            copy(degree,degree+n,remaining);work=0;depth=0;limit=lim;freeCount=n;
            return dfs();
        }
        bool run(Quick &q){
            for(int N:{8,9,10})if(!check(q,N,30000))return false;
            return true;
        }
    } layerTest;
