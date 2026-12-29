// A radial potential gives the innermost small obstructions priority.
#define TRANSFER_LIBRARY
#include "transfer.cpp"
struct Radial:Transfer{
    double A,C,W,Temp;
    vector<double> wt;
    double err(int i=0){
        double t=0;
        for(;i<int(logH.size());++i){
            auto [p,m]=logH[i];t+=(m?-1:1)*wt[p/11];
        }
        return t;
    }
    int radius(int p){return N-V[p/11].x[v];}
    pair<double,int> losses(){
        double t=0;int r0=r+1;
        for(auto&s:hard)for(int p:s){t+=wt[p/11];r0=min(r0,radius(p));}
        return {t,r0};
    }
    int step1(){
        int k=rnd(hc()+1)>=h(0);
        if(!count(k))k=1-k;
        int u=-1;
        if(hc()&&rnd(5)){
            int best=r+1,p=0;int n=1+rnd(6);
            for(int j=0;j<n;j++){
                int kk=rnd(hc())>=h(0);int q=hard[kk][rnd(h(kk))];
                if(radius(q)<best){p=q;best=radius(q);k=kk;}
            }
            u=pick(k,tabu,rnd(3)?6:24,p);
        }else u=pick(k,tabu,rnd(3)?9:28);
        if(u<0)return 0;
        int path[20],n=0;
        int oldH=hc(),oldB=count(1),oldA=count(0);
        int lim=1+rnd(3)+(rnd(2)?0:rnd(10));
        double de=0;
        while(n<lim&&u>=0){
            int from=logH.size();
            path[n++]=u;change(u);
            de=err()+C*(count(1)-oldB)+W*(count(1)-oldB-count(0)+oldA)/11.;
            if(n==lim||de<0||(de<.09&&rnd(2))||de>7.0)break;
            k=V[u].type;int p=fresh(k,from);
            if(p<0&&rnd(4))break;
            u=pick(k,u,10,p);
            for(int j=0;j<n;j++)if(path[j]==u)u=-1;
        }
        if(de>0&&rnd.uniform()>exp(-de/Temp)){
            undo();for(int j=0;j<n;j++)V[path[j]].type^=1;
            return 0;
        }
        commit();tabu=path[0];return 1;
    }
    void runO(string path,int secs,int lim,double scale,double temp,double w,int method){
        cap=lim;A=scale;
        wt.resize(M);
        for(int u=0;u<M;u++)wt[u]=1+scale*exp(-double(N-V[u].x[v])*.052);
        double start=sec(),last=0,best=1e30;
        long long it=0,good=0;
        for(int round=0;;round++){
            global(12);double now=sec()-start;
            auto [val,d]=losses();val+=w*.65*count(1)/11.;
            cerr<<"R "<<round<<" t "<<now<<" it "<<it<<" accept "<<good<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" min "<<d<<" E "<<val<<"\n";
            if(val<best){dump(path+".best");best=val;status(path,3000);}
            if(now-last>45){dump(path+".ck");last=now;}
            if(now>=secs||(!hc()&&!count(1)))break;
            Temp=temp*(round%6==4?1.19:round%6==5?.87:1.);
            C=(round%5==4?.09:.046)*w;
            W=(round%5==4?.06:.47)*w;
            if(method&&round%method==method-1&&count(1)){
                mark();attempts=singles=swaps=multi=pred=wrong=0;
                for(int u:donors){
                    if(V[u].type)tryone(u,13);
                    if(pred>=400||attempts>15000)break;
                }
                cerr<<"transfer "<<attempts<<" "<<singles<<" "<<swaps<<" "<<pred<<"\n";
            }
            for(int j=0;j<350000&&total();j++,it++){
                if(j%8192==8191)refresh(cap);
                good+=step1();
            }
        }
        status(path+".last",3000);dump(path+".last");
    }
};
int main(int argc,char**argv){
    if(argc<12)return 2;
    rnd.x=argc>12?atoi(argv[12]):17923;
    Radial s;s.load(stoi(argv[1]),stoi(argv[2]),stoi(argv[3]),argv[4]);
    s.runO(argv[5],atoi(argv[6]),atoi(argv[7]),atof(argv[8]),atof(argv[9]),atof(argv[10]),atoi(argv[11]));
}
