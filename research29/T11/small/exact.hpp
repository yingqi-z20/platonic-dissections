    // Necessary relations on the 24 binary choices at each source y.
    // For a fully assigned row with two terms they must be exact complements.
    struct Labels{
        Bit odd;
        int par[MAXS],few[MAXS],sz[MAXS],logY[2800],logP[2800],n;
        Word H[MAXS],oldH[2800];
        int mul[48][48],inv[48];
        void init(){
            for(int a=0;a<48;a++)for(int b=0;b<48;b++){
                P t{};for(int j=0;j<4;j++)t[j]=perms[a%24][perms[b%24][j]];
                int k=lower_bound(perms.begin(),perms.end(),t)-perms.begin();
                mul[a][b]=k+24*((a/24)^(b/24));
                if(!mul[a][b])inv[b]=a;
            }
        }
        void start(int k){
            n=0;for(int i=0;i<k;i++)par[i]=i,few[i]=0,H[i]=1,sz[i]=1;
        }
        bool push(int x,Word mask){
            if(mask==H[x])return true;
            // H[x] is the signed stabilizer of the label function at the root.
            Word c=mask;
            // Explicitly close under multiplication and reject odd identity.
            for(;;){
                Word last=c;
                for(Word p=c;p;p&=p-1)for(Word q=c;q;q&=q-1)c|=1ULL<<mul[firstbit(p)][firstbit(q)];
                if(c>>24&1)return false;
                if(c==last)break;
            }
            if(c!=H[x]){
                assert(n<2800);
                logY[n]=x;logP[n]=-1;oldH[n++]=H[x];H[x]=c;
            }
            return true;
        }
        void undo(int k){
            while(n>k){
                --n;int x=logY[n],y=logP[n];
                if(y==-1)H[x]=oldH[n];
                else {par[x]=x;few[x]=0;sz[y]-=sz[x];}
            }
        }
        int root(int &x,int g){
            while(x!=par[x]){g=mul[few[x]][g];x=par[x];}
            return g;
        }
        bool link(int x,int p,int y,int q){
            // X_x(p*s) = 1-X_y(q*s). Signed transforms map local to parent.
            p=root(x,p);q=root(y,q+24);
            int g=mul[q][inv[p]];
            if(x==y){
                bool prior=H[x]>>24;
                bool ok=push(x,H[x]|(1ULL<<g));
                if(ok&&!prior&&H[x]>>24)odd|=Bit(1)<<x;
                return ok;
            }
            if(sz[x]>sz[y]){swap(x,y);g=inv[g];}
            if(H[x]!=1){
                Word mask=0;
                for(Word z=H[x];z;z&=z-1)mask|=1ULL<<mul[g][mul[firstbit(z)][inv[g]]];
                if(!push(y,mask|H[y]))return false;
            }
            assert(n<2800);logY[n]=x;logP[n++]=y;
            few[x]=g;par[x]=y;sz[y]+=sz[x];return true;
        }
    } labs;
    int beforeLabels[11],pairN[165],pairAt[165][2];
    bool closepair(int depth){
        labs.odd=0;
        int d=historyW[depth];
        for(int i=0;i<nS;i++){
            int t=dst[d][i];
            if(pairN[t]!=2||site[t]&active)continue;
            int a=-1;
            for(int j=0;j<depth;j++)if(pre[historyW[j]][t]>=0){a=j;break;}
            assert(a>=0);
            int e=historyG[depth],f=historyG[a];
            if(!labs.link(back[d][e][t],labs.inv[e],back[historyW[a]][f][t],labs.inv[f]))return false;
        }
        return true;
    }
    void startlabels(){
        labs.init();labs.start(nS);
        for(int i=0;i<nT;i++){
            pairN[i]=0;
            for(int j=0;j<n;j++)if(site[i]>>j&1)pairN[i]+=left[j];
        }
    }
