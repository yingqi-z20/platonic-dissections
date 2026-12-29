    // A row sums to 1. A shorter row contained in it forces the
    // extra entries to zero. Entries need not be integral.
    bool possible(Mask allow, int type) const {
        Mask need = type==1 ? bit(0) : type==2 ? bit(24) : 0;
        if(need && !(allow & need))return false;
        Mask a[24];
        for(int j=0;j<24;j++)a[j]=bit(24+j);
        Mask roles=0;
        for(Mask x=allow&full;x;x&=x-1){
            int i=__builtin_ctzll(x);
            roles|=bit(int(find(group[i].begin(),group[i].end(),0)-group[i].begin()));
            for(Mask y=span[i];y;y&=y-1)a[__builtin_ctzll(y)]|=bit(i);
        }
        // Called only after all integer patterns failed. With at most
        // two roles, threshold rounding would give an integer pattern.
        if(__builtin_popcountll(roles)<=2)return false;
        for(int i=0;i<24;i++){
            a[i]&=allow;
            if(!a[i])return false;
        }
        for(;;){
            Mask del=0;
            for(int i=0;i<24;i++)for(int j=0;j<i;j++){
                Mask t=a[i]&a[j];
                if(t==a[i] || t==a[j])del|=a[i]^a[j];
            }
            if(!del){
                Mask use=0;for(auto row:a)use|=row;
                return lp(use,type);
            }
            if(del&need)return false;
            for(auto& row:a)if(!(row&=~del))return false;
        }
    }
    // A feasible packing satisfies Ay<=1. Slack variables are J.
    // First maximize the covered mass on forbidden J rows, then
    // maximize the requested entry. A dual witness is checked on rejection.
    mutable map<Mask,bool> memo;
    bool lp(Mask allow,int type)const {
        const Mask key=allow|(Mask(type)<<48);
        auto it=memo.find(key);
        if(it!=memo.end())return it->second;
        auto check=[&]()->bool{
            const Mask goal=full&~(allow>>24);
            Z a[26][49]{};
            int bas[24]{};
            auto coeff=[&](int i,int j)->Z{
                return j<24?((span[j]>>i)&1):(j==24+i);
            };
            const Mask active=(allow&full)|(full<<24);
            for(int i=0;i<24;i++){
                bas[i]=24+i;
                for(int j=0;j<48;j++)a[i][j]=coeff(i,j);
                a[i][48]=1;
            }
            for(int j=0;j<24;j++){
                a[24][j]=-__builtin_popcountll(goal&span[j]);
                if(type==1)a[25][j]=-Z(j==0);
                if(type==2)a[25][j]=coeff(0,j);
            }
            if(type==2)a[25][48]=1;
            Z den=1;
            for(int iter=0;iter<300;iter++){
                int s=-1;
                for(int j=0;j<48;j++)if((active&bit(j))&&(a[24][j]<0||(a[24][j]==0&&a[25][j]<0))){
                    s=j;break;
                }
                if(s<0){
                    if(a[24][48]==den*__builtin_popcountll(goal)&&(type==0||a[25][48]>0))return true;
                    // Direct integer dual certificate. Allowed variables
                    // must have nonnegative column dot products (lexically).
                    W sum=0,t=0;
                    for(int i=0;i<24;i++){
                        sum+=a[24][24+i]-den*Z((goal>>i)&1);
                        t+=a[25][24+i]+den*Z(i==0&&type==2);
                    }
                    for(int j=0;j<48;j++)if(allow&bit(j)){
                        W x=0,y=0;
                        for(int i=0;i<24;i++)if(coeff(i,j)){
                            x+=a[24][24+i]-den*Z((goal>>i)&1);
                            y+=a[25][24+i]+den*Z(i==0&&type==2);
                        }
                        if((type==1&&j==0)||(type==2&&j==24))y-=den;
                        assert(x>0||(x==0&&y>=0));
                    }
                    assert(sum<0||(sum==0&&t==0&&type));
                    return false;
                }
                int r=-1;
                for(int i=0;i<24;i++)if(a[i][s]>0){
                    if(r<0){r=i;continue;}
                    W t=W(a[i][48])*a[r][s]-W(a[r][48])*a[i][s];
                    if(t<0||(t==0&&bas[i]<bas[r]))r=i;
                }
                assert(r>=0&&den>0&&den<(Z(1)<<40));
                Z nd=a[r][s];
                for(int i=0;i<26;i++)if(i!=r){
                    Z factor=a[i][s];
                    if(!factor&&nd==den)continue;
                    for(int j=0;j<49;j++){
                        W q=W(a[i][j])*nd-W(a[r][j])*factor;
                        assert(q%den==0);
                        q/=den;
                        assert(q>-(W(1)<<40)&&q<(W(1)<<40));
                        a[i][j]=Z(q);
                    }
                }
                den=nd;bas[r]=s;
            }
            return true;
        };
        bool b=check();if(memo.size()<50000)memo[key]=b;
        return b;
    }
