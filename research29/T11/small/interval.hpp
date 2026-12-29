    // Necessary bounds on 24 F, which is an integer. Two-term rows joined
    // by Labels share a count variable, possibly replaced by its complement.
    bool intervals(int depth,State &s){
        if(depth<2)return true;
        int root[MAXS],flip[MAXS],lo[MAXS],hi[MAXS],unit[MAXS];
        bool changed=false;
        for(int i=0;i<nS;i++){
            int g=i;
            flip[i]=labs.root(g,0)/24;root[i]=g;
            if(i==g){
                if(labs.H[i]>>24)lo[i]=hi[i]=12,unit[i]=1;
                else lo[i]=0,hi[i]=24,unit[i]=__builtin_popcountll(labs.H[i]);
            }
        }
        auto limit=[&](int r,int a,int b){
            if(a>lo[r]){
                if(a>hi[r])return false;
                lo[r]=((a+unit[r]-1)/unit[r])*unit[r];changed=true;
            }
            if(b<hi[r]){
                if(b<lo[r])return false;
                hi[r]=(b/unit[r])*unit[r];changed=true;
            }
            return lo[r]<=hi[r];
        };
        for(int i=0;i<nS;i++){
            int t=-1;
            if(s.one>>i&1)t=24;
            if(s.zero>>i&1)t=0;
            if(t<0&&mod.count>nS/2)t=mod.forced[i];
            if(t>=0){
                if(flip[i])t=24-t;
                if(!limit(root[i],t,t))return false;
            }
        }
        for(int round=0;round<6;round++){
            changed=false;
            int mult[MAXS]={};int cn=0;
            for(int i=0;i<nS;i++){
                mult[root[i]]+=1-2*flip[i];
                cn+=24*flip[i];
            }
            int total_lo=cn,total_hi=cn;
            for(int i=0;i<nS;i++)if(int m=mult[i]){
                total_lo+=m*(m>0?lo[i]:hi[i]);total_hi+=m*(m>0?hi[i]:lo[i]);
            }
            if(total_lo>360||total_hi<360)return false;
            for(int i=0;i<nS;i++)if(int m=mult[i]){
                int min0=lo[i],max0=hi[i];
                if(m>0){max0=lo[i]+(360-total_lo)/m;min0=hi[i]-(total_hi-360)/m;}
                else {min0=hi[i]-(360-total_lo)/(-m);max0=lo[i]+(total_hi-360)/(-m);}
                if(!limit(i,min0,max0))return false;
                mult[i]=0;
            }
            for(int k=0;k<nT;k++){
                if(!hit[k])continue;
                Bit rows=hit[k];
                bool exact=!(active&site[k]);
                if(exact&&pairN[k]==2)continue;
                if(!dup[k]&&!(rows&(rows-1))&&!exact)continue;
                int low=0,high=0;Bit indices=0;
                if(!dup[k]){
                    for(;rows;rows&=rows-1){
                        int v=bit0(rows),j=root[v],z=flip[v];
                        mult[j]+=1-2*z;indices|=Bit(1)<<j;low+=24*z;
                    }
                }else{
                    for(int i=0;i<=depth;i++){
                        int v=back[historyW[i]][historyG[i]][k];
                        if(v==255)continue;
                        int j=root[v],z=flip[v];
                        mult[j]+=1-2*z;indices|=Bit(1)<<j;low+=24*z;
                    }
                }
                high=low;
                for(Bit r=indices;r;r&=r-1){
                    int j=bit0(r),m=mult[j];
                    low+=m*(m>0?lo[j]:hi[j]);
                    high+=m*(m>0?hi[j]:lo[j]);
                }
                if(low>24||(exact&&high<24))return false;
                while(indices){
                    int j=bit0(indices),m=mult[j];indices&=indices-1;
                    mult[j]=0;if(!m)continue;
                    int l=lo[j],h=hi[j];
                    if(m>0){
                        h=lo[j]+(24-low)/m;if(exact)l=hi[j]-(high-24)/m;
                    }else{
                        l=hi[j]-(24-low)/(-m);if(exact)h=lo[j]+(high-24)/(-m);
                    }
                    if(!limit(j,l,h))return false;
                }
            }
            if(!changed)break;
        }
        for(int i=0;i<nS;i++){
            int t=root[i];
#ifdef CAPS
            int low=flip[i]?24-hi[t]:lo[t],high=flip[i]?24-lo[t]:hi[t];
            if(low>0)s.some|=Bit(1)<<i;
            if(low>=12)s.mid|=Bit(1)<<i;
            if(low>12)s.high|=Bit(1)<<i;
            if(high<24)s.cut|=Bit(1)<<i;
#endif
            if(lo[t]!=hi[t])continue;
            int x=flip[i]?24-lo[t]:lo[t];
            if(x==0)s.zero|=Bit(1)<<i;
            if(x==24)s.one|=Bit(1)<<i;
            if(t==i){
                Mod::Row r{};r.a[i]=1;r.a[nS]=x;
                if(!mod.add(r,nS))return false;
            }
        }
        return true;
    }
