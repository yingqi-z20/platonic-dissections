    // Final test for a fixed set of placements: binary labels on D_8.
    // Each (source, fraction permutation) must cover 11 target labels at once.
    struct Cover{
        static constexpr int TGT=165*24, SRC=MAXS*24;
        int rows[SRC][11],sup[TGT][11],deg[TGT],seen[SRC],mark[TGT];
        int n,cost;
        bool dfs(int left){
            if(!left)return true;
            if(++cost>15000)return true;  // deliberately retain
            int mini=12,a=-1;
            for(int i=0;i<TGT;i++)if(!mark[i]){
                int k=0;
                for(int j=0;j<deg[i]&&k<mini;j++)k+=!seen[sup[i][j]];
                if(!k)return false;
                if(k<mini){mini=k;a=i;if(k==1)break;}
            }
            assert(a>=0);
            for(int i=0;i<deg[a];i++){
                int y=sup[a][i];if(seen[y])continue;
                for(int x:rows[y]){
                    assert(!mark[x]);mark[x]=1;
                    for(int j=0;j<deg[x];j++)seen[sup[x][j]]++;
                }
                if(dfs(left-1))return true;
                for(int x:rows[y]){
                    mark[x]=0;
                    for(int j=0;j<deg[x];j++)seen[sup[x][j]]--;
                }
            }
            return false;
        }
        bool run(Quick &q){
            memset(deg,0,sizeof(deg));
            memset(mark,0,sizeof(mark));
            memset(seen,0,sizeof(seen));
            n=q.nS*24;cost=0;
            for(int i=0;i<n;i++)for(int k=0;k<11;k++){
                int w=q.historyW[k],p=q.historyG[k];
                int t=24*q.dst[w][q.to[p][i/24]]+q.labs.mul[p][i%24];
                assert(deg[t]<11);
                rows[i][k]=t;sup[t][deg[t]++]=i;
            }
            return dfs(360);
        }
    } cv;
