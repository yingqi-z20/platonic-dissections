    vector<unsigned char> locked;
    void markLocked(){
        if(locked.empty())locked.resize(mate.size());
        else fill(locked.begin(),locked.end(),0);
        int n=0;
        for(int b:holes[1])if(!socket[b]){que[n++]=b;locked[b]=1;}
        int roots=n,lo=K,hi=0,nactive=0;
        for(int i=0;i<n;i++){
            int b=que[i];auto x=point(b/11);
            lo=min(lo,::lo(x));hi=max(hi,::hi(x));
            for(int j=0;j<3;j++){
                int a=neighbor(b,j);
                if(a<0||mate[a]==OFF)continue;
                assert(mate[a]>=0&&!socket[mate[a]]);
                nactive++;
                if(!locked[mate[a]]){que[n++]=mate[a];locked[mate[a]]=1;}
            }
        }
        cerr<<"mark B roots "<<roots<<" reached "<<n<<" range "<<lo<<".."<<hi<<" arcs "<<nactive<<endl;
    }
    bool isLocked(int n){
        if(locked.empty())return false;
        int e=0,s=min(n,cap);
        for(int i=0;i<s;i++)e+=locked[que[i]];
        return 4*e>=3*s;
    }
