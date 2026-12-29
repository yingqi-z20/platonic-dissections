    // Only called for the d=2 boards. Order the shifts once, putting first
    // the one chosen before the first permutation. Compare all output
    // renamings stabilizing the shift multiset, followed by input renamings.
    struct Leader {
        int m,h[24],from[24][11],ord[11],of[56],times[11],root;
        unsigned char conjugate[24][24][24];
        void prepare(Quick&q) {
            assert(q.d==2);
            fill(of,of+56,-1);
            for(int i=0;i<q.n;i++)of[q.group[i]]=i,times[i]=q.left[i];
            m=0;
            for(int a=0;a<24;a++){
                bool ok=true;
                for(int i=0;i<q.n;i++){
                    int j=of[q.re[q.group[i]][a]];
                    if(j<0||times[i]!=times[j]){ok=false;break;}
                    from[m][j]=i;
                }
                if(!ok)continue;
                h[m]=a;
                for(int p=0;p<24;p++)for(int g=0;g<24;g++)
                    conjugate[m][p][g]=q.labs.mul[q.labs.mul[a][g]][q.labs.inv[q.labs.mul[a][p]]];
                m++;
            }
        }
        void setfirst(Quick&q,int first) {
            root=first;ord[0]=first;
            for(int i=0,j=1;i<q.n;i++)if(i!=root)ord[j++]=i;
            // Score based solely on the initial board. It plays no role in validity.
            int sc[11]={};
            for(int i=0;i<q.n;i++){
                for(int j=0;j<q.nS;j++)sc[i]+=q.site[q.dst[q.group[i]][j]]==(1u<<i);
                sc[i]=35*sc[i]/times[i]+5*times[i];
            }
            sort(ord+1,ord+q.n,[&](int a,int b){return sc[a]==sc[b]?a<b:sc[a]>sc[b];});
        }
        bool canonical(Quick&q,int depth){
            if(depth>7)return true;
            unsigned mask[11]={};
            for(int i=0;i<=depth;i++)
                mask[of[q.historyW[i]]]|=1u<<(23-q.historyG[i]);
            for(int k=0;k<m;k++){
                for(unsigned piv=mask[from[k][root]];piv;piv&=piv-1){
                    int p=23-__builtin_ctz(piv);
                    if(!k&&!p)continue;
                    for(int u=0;u<q.n;u++){
                        int i=ord[u],j=from[k][i];
                        if(!mask[i]||!mask[j])break;
                        unsigned a=mask[i],b=0;
                        for(unsigned z=mask[j];z;z&=z-1)
                            b|=1u<<(23-conjugate[k][p][23-__builtin_ctz(z)]);
                        // All future choices in i are larger numbers, hence
                        // add lower bits. Known choices in j give a lower bound.
                        unsigned hi=q.left[i] ? a|((1u<<(23-q.prev[i]))-1u) : a;
                        if(b>hi)return false;
                        if(b!=a||q.left[i]||q.left[j])break;
                    }
                }
            }
            return true;
        }
    } lead;
