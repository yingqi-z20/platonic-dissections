// Alternating-reach cut prices for localization near a vertex.
#define LOCAL_LIBRARY
#include "local.cpp"
struct Dual:Local {
    vector<unsigned char> flags;
    vector<int> weighted,lev;
    int price(int u,int low,int hi){
        int rate=0;
        for(int p=11*u;p<11*u+11;p++){
            unsigned char r=flags[p];
            if(side(p)!=V[u].type){
                r=0;
                for(int j=0;j<deg(p);j++){
                    int b=neighbor(p,j);
                    if(b>=0&&mate[b]!=OFF)r|=flags[b];
                }
                if(side(p)==1)r&=1;
                else r&=2;
            }
            // min cut, max cut, or ambiguous.
            rate+=r==2?hi:r==1?0:low;
        }
        return rate;
    }
    void dual(){
        weighted.clear();flags.assign(M*11,0);lev.assign(M,0);
        for(int k=0;k<2;k++){
            vector<int> queue=holes[k];int bit=1<<k;
            for(int p:queue)flags[p]|=bit;
            for(int i=0;i<int(queue.size());i++){
                int p=queue[i];
                for(int j=0;j<deg(p);j++){
                    int b=neighbor(p,j);
                    if(b<0||mate[b]<0||flags[b]&bit)continue;
                    int a=mate[b];flags[b]|=bit;flags[a]|=bit;
                    queue.push_back(a);
                }
            }
            cerr<<" R"<<k<<"="<<queue.size();
        }
        int ct[3]={};
        for(int u=0;u<M;u++)if(V[u].fixed<0){
            int w=price(u,0,1);
            if(V[u].type&&w>0){
                for(int j=0;j<w;j++)weighted.push_back(u);
                ct[w<4?0:w<9?1:2]++;
            }
            lev[u]=price(u,1,5);
        }
        cerr<<" release "<<ct[0]<<" "<<ct[1]<<" "<<ct[2]<<"\n";
    }
    double beta=0;
    int proposal(double temp){
        int k=rnd(hc()+count(1)/8+1)>=h(0);
        if(!count(k))k=1-k;
        int u=-1;
        if(!weighted.empty()&&rnd(10)<4){
            u=weighted[rnd(weighted.size())];
            if(!V[u].type)return 0;
            k=1;
        }else u=pick(k,tabu,rnd(3)?7:30);
        if(u<0)return 0;
        int path[12],n=0;
        int H0=hc(),B0=count(1),coef=0;
        int lim=1+rnd(2)+(rnd(2)?0:rnd(8));
        double de=0;
        while(n<lim&&u>=0){
            int from=logH.size();
            k=V[u].type;coef+=(1-2*k)*lev[u];
            path[n++]=u;change(u);
            de=hc()-H0+penalty*(count(1)-B0)+beta*coef/5.;
            if(n==lim||de<-0.05||(de<.02&&rnd(3)))break;
            k^=1;int f=fresh(k,from);
            if(f<0&&rnd(2))break;
            u=pick(k,u,10,f);
            for(int j=0;j<n;j++)if(path[j]==u)u=-1;
        }
        if(de>0&&rnd.uniform()>exp(-de/temp)){
            undo();
            for(int j=0;j<n;j++)V[path[j]].type^=1;
            return 0;
        }
        commit();tabu=path[0];return 1;
    }
    void runD(string path,int seconds,double temp,double w,int lim){
        cap=lim;beta=w;penalty=.057;
        double start=sec(),best=1e30;
        int good=0,it=0;
        for(int round=0;;round++){
            global(8);dual();
            double t=sec()-start;
            double val=hc()+.2*(count(1)-h(1));
            cerr<<"time "<<t<<" step "<<it<<" good "<<good<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" val "<<val<<"\n";
            if(val<best){dump(path+".best");best=val;status(path,2500);}
            if(t>=seconds||!val)break;
            for(int j=0;j<25000&&total();j++,it++){
                if(j%2000==1999)refresh(cap);
                good+=proposal(temp);
            }
        }
        dump(path+".last");
    }
};
int main(int argc,char **argv){
    if(argc<7)return 2;
    rnd.x=argc>10?atoi(argv[10]):417;
    Dual s;s.load(stoi(argv[1]),stoi(argv[2]),stoi(argv[3]),argv[4]);
    s.runD(argv[5],atoi(argv[6]),argc>7?atof(argv[7]):.18,argc>8?atof(argv[8]):.105,argc>9?atoi(argv[9]):30);
}
