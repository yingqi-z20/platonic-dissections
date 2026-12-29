#ifdef LABELS
#include "exact.hpp"
#endif
    // Incremental necessary linear equations over F_29. The variables are
    // counts among 24 labels, so a determined residue above 24 is impossible.
    struct Mod {
        static constexpr int mod=29;
        struct Row{unsigned char a[MAXS+1];};
        Row basis[MAXS];int pivot[MAXS],count,stack[MAXS];
        int inverse[mod];
        int forced[MAXS];
        void start(){
            for(int a=1;a<mod;a++)for(int j=1;j<mod;j++)if(a*j%mod==1)inverse[a]=j;
            count=0;fill(pivot,pivot+MAXS,-1);
        }
        void undo(int t){
            while(count>t)pivot[stack[--count]]=-1;
        }
        bool add(Row& v,int n){
            for(int i=0;i<n;i++){
                if(!v.a[i])continue;
                if(pivot[i]<0){
                    int x=inverse[v.a[i]];
                    auto& f=basis[i];
                    for(int j=i;j<=n;j++)f.a[j]=int(v.a[j])*x%mod;
                    pivot[i]=count;stack[count++]=i;
                    return true;
                }
                auto& f=basis[i];
                int q=mod-v.a[i];
                for(int j=i+1;j<=n;j++)v.a[j]=(int(v.a[j])+q*f.a[j])%mod;
            }
            return v.a[n]==0;
        }
        bool determined(int n,int necessity){
            int sum=0,upper=0;
            for(int i=n-1;i>=0;i--){
                if(pivot[i]==-1){forced[i]=-1;upper+=24;continue;}
                auto&f=basis[i];int v=f.a[n];
                bool known=true;
                for(int k=i+1;k<n;k++)if(f.a[k]){
                    if(forced[k]<0){known=false;break;}
                    v+=f.a[k]*(mod-forced[k]);
                }
                if(!known){forced[i]=-1;upper+=24;continue;}
                forced[i]=v%mod;if(forced[i]>24)return false;
                sum+=forced[i];upper+=forced[i];
            }
            return sum<=necessity&&upper>=necessity;
        }
    } mod;
    int before[11],bonus[11];
    void beginboard(){
#ifdef LABELS
        startlabels();
#endif
        mod.start();Mod::Row v{};
        fill(v.a,v.a+nS,1);v.a[nS]=15*24%29;
        bool ok=mod.add(v,nS);assert(ok);
    }
    void revert(int depth){
#ifdef LABELS
        labs.undo(beforeLabels[depth]);
#endif
        mod.undo(before[depth]);
    }
    int rankbonus(int i){
        int a=0;
        for(int j=0;j<nS;j++)if((site[dst[group[i]][j]]&active)==(1u<<i))a++;
        return 35*a/left[i];
    }
    bool extend(int depth){
        before[depth]=mod.count;
#ifdef LABELS
        beforeLabels[depth]=labs.n;
        if(!closepair(depth))return false;
        for(Bit q=labs.odd;q;q&=q-1){
            Mod::Row r{};r.a[bit0(q)]=1;r.a[nS]=12;
            if(!mod.add(r,nS))return false;
        }
#endif
        int w=historyW[depth];
        int gp=historyG[depth];
        // A pair of vertex placements with the same shift and input vertex
        // cannot differ by an order-3 permutation: the 6 labels at a vertex
        // must be partitioned into two complementary classes.
        if(depth>0&&*max_element(W[w].begin(),W[w].end())==d){
            int k=max_element(W[w].begin(),W[w].end())-W[w].begin();
            int rows=0,h=-1;
            for(int j=0;j<=depth;j++)if(historyW[j]==w){rows++;if(j<depth)h=historyG[j];}
            int pos=0;while(group[pos]!=w)pos++;
            if(rows==2&&left[pos]==0){
                int match=0,which=-1;
                for(int l=0;l<4;l++)if(perms[h][l]==perms[gp][l]){match++;which=perms[h][l];}
                if(match==1&&which==k)return false;
            }
        }
        for(int a=0;a<nS;a++){
            int t=dst[w][a];
            if(active&site[t])continue;
            Mod::Row v{};v.a[nS]=24;
            for(int j=0;j<=depth;j++){
                int z=back[historyW[j]][historyG[j]][t];
                if(z!=255)v.a[z]++;
            }
            if(!mod.add(v,nS))return false;
        }
        if(mod.count>nS/2){
            if(!mod.determined(nS,24*15))return false;
            int cap[165]={};
            for(int a=0;a<nS;a++)if(mod.forced[a]>0)for(int i=0;i<=depth;i++){
                int j=dst[historyW[i]][to[historyG[i]][a]];
                cap[j]+=mod.forced[a];if(cap[j]>24)return false;
            }
        }
        return true;
    }
#ifdef INTERVAL
#include "interval.hpp"
#endif
