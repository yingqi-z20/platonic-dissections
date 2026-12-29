// Exact repair from an existing, almost full matching. When the search from
// a free slot fails, no vertex of that alternating tree can participate in
// a later augmenting path from the same side, until the type table changes.
    int bfs(int r, int depth,int bad){
        assert(freep(r));rolltag();int n=1;
        que[0]=r;tag[r]=stamp;par[0]=-1;
        for(int a=0;a<n&&a<depth;a++){
            int p=que[a];
            for(int j=0;j<deg(p);j++){
                int b=neighbor(p,j);if(b<0)continue;
                int c=mate[b];
                if(c<OFF){
                    delfree(b);delfree(r);
                    for(int i=a;i>=0;i=par[i]){
                        int z=que[i],old=mate[z];mate[b]=z;mate[z]=b;b=old;
                    }
                    return -1;
                }
                if(c>=0&&tag[c]!=stamp&&tag[c]!=bad){
                    tag[c]=stamp;que[n]=c;par[n++]=a;
                }
            }
        }
        if(n<=depth)for(int i=0;i<n;i++)tag[que[i]]=bad;
        return n;
    }
    void repair(){
        commit();
        for(auto &s:hard)while(!s.empty())changeH(s.back(),false);
        if(que.size()<mate.size()){
            que.resize(mate.size());par.resize(que.size());
        }
        for(int l:{64,768,9000,INF}){
            if(!count(0)||!count(1))break;
            int k=count(0)>count(1);rolltag();int bad=stamp;
            for(int i=count(k)-1;i>=0 && count(k^1);i--)bfs(holes[k][i],l,bad);
        }
        refresh(cap);
    }
    double E(double pen,double reg){
        int d=count(1)-count(0)+h(0)-h(1);
        return hc()+pen*abs(d)/11.+reg*total();
    }
    int selectone(int k,int avoid,int p=-1){
        if(!count(k))return -1;
        if(p<0)p=h(k)&&rnd(10)?hard[k][rnd(h(k))]:holes[k][rnd(count(k))];
        int m=reach(p,cap,false),u=-1,t=0;
        int R=1+rnd(min(m,rnd(3)?8:64));
        for(int i=0;i<R;i++){
            int a=i?que[rnd(min(m,cap))]:p;
            auto take=[&](int v){
                if(v!=avoid && V[v].fixed<0 && V[v].type==k && !rnd(++t))u=v;
            };
            take(a/11);
            for(int j=0;j<deg(a);j++){
                int b=neighbor(a,j);if(b>=0&&mate[b]==OFF)take(b/11);
            }
        }
        return u;
    }
    bool improve(double heat,double pen,double reg){
        int k=hc()&&rnd(12)?(rnd(hc())>=h(0)):(count(0)<count(1));
        if(!count(k))k^=1;
        int u=selectone(k,rnd(4)?tabu:-1);
        if(u<0)return false;
        double e=E(pen,reg);
        int flips[14],n=0,m=1+rnd(rnd(5)?3:11);
        while(n<m){
            if(u<0||find(flips,flips+n,u)!=flips+n)break;
            int start=logH.size();
            flips[n++]=u;change(u);
            double d=E(pen,reg)-e;
            if(n==m||d>4.1||d<-.5||(!(n&1)&&rnd(3)))break;
            k^=1;
            u=selectone(k,u,rnd(5)?fresh(k,start):-1);
        }
        double d=E(pen,reg)-e;
        if(d>0&&rnd.uniform()>exp(-d/heat)){
            undo();for(int i=0;i<n;i++)V[flips[i]].type^=1;
            return false;
        }
        commit();tabu=flips[0];return true;
    }
    template<class Handler>
    void solve(Handler output,const string&path,int duration,double heat,double pen,double reg,int limit,int iters){
        cap=limit;double start=sec(),check=0,next=0,record=1e20;
        int best=INF,good=0,it=0;
        for(int r=0;;r++){
            if(r==0||sec()>=check||!hc()||sec()-start>=duration){
                repair();
                check=sec()+min(15.,.02*total());
                if(total()<best){
                    best=total();output(path+".best");
                }
                if(E(pen,reg)<record){
                    record=E(pen,reg);output(path+".low");
                }
                cerr<<"t "<<sec()-start<<" iter "<<it<<" accept "<<good<<" free "<<count(0)<<" "<<count(1)
                    <<" hard "<<h(0)<<" "<<h(1)<<" E "<<E(pen,reg)<<" best "<<best<<" low "<<record<<endl;
                if(!total()){output(path+".sol");break;}
                if(sec()-start>=duration)break;
            }
            for(int j=1;j<=iters&&total();j++){
                it++;good+=improve(heat*(1.17-.34*j/iters),pen,reg);
                if(j%max(256,min(6000,total()*10))==0)refresh(cap);
                if(!(j%512)&&sec()-start>=duration)break;
                if(!hc()&&!diff())break;
            }
            refresh(cap);
        }
        output(path+".last");
    }
