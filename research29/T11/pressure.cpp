// Local search favoring a low density at the apex, with a variable furthest cut.
#define LOCAL_LIBRARY
#include "local.cpp"
struct Pressure:Local{
    double weight=0,limiter=0;int shift=0;
    double E(){
        int d=count(1)-count(0)+h(0)-h(1);
        return h(0)+h(1)+weight*d/11.+limiter*(count(1)-h(1));
    }
    int work(double temp){
        int k=rnd(hc()+3)>=h(0);if(!count(k))k=1-k;
        int root=h(k)?hard[k][rnd(h(k))]:holes[k][rnd(count(k))];
        if(k==1&&rnd(13)==0)root=holes[k][rnd(count(k))];
        int u=pick(k,tabu,rnd(3)?7:22,root);
        if(u<0)return 0;
        int path[20],n=0;
        double e0=E();
        int lim=1+rnd(2)+(rnd(2)?0:rnd(13));
        while(n<lim&&u>=0){
            int from=logH.size();
            path[n++]=u;change(u);
            if(n==lim||E()<e0||(E()==e0&&rnd(2))||E()>e0+4.1)break;
            k=V[u].type;
            int p=fresh(k,from);
            if(p<0&&rnd(2))break;
            u=pick(k,u,12,p);
            for(int j=0;j<n;j++)if(path[j]==u)u=-1;
        }
        double de=E()-e0;
        if(de>0&&rnd.uniform()>exp(-de/temp)){
            undo();
            for(int j=0;j<n;j++)V[path[j]].type^=1;
            return 0;
        }
        commit();tabu=path[0];return 1;
    }
    void go(string path,int seconds,double temp,double w,double lim,int limit){
        cap=limit;weight=w;limiter=lim;
        double start=sec(),next=0,ck=0,best=1e30;
        int it=0,good=0,interval=8192;
        global(10);
        for(;;){
            double t=sec()-start;
            if(t>=next||t>=seconds){
                cerr<<"t "<<t<<" it "<<it<<" good "<<good<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" e "<<E()<<" best "<<best<<"\n";
                next=t+5;
            }
            if((t>=ck||t>=seconds)&&E()<best){
                dump(path+".best");best=E();ck=t+7;status(path,3000);
            }
            if(t>=seconds||!hc())break;
            for(int j=0;j<interval&&total()&&hc();j++,it++)good+=work(temp);
            refresh(cap);
            if(it%524288==0||!hc())global(8);
        }
        global(12);dump(path+".last");status(path+".last",2000);
    }
};
#ifndef PRESSURE_LIBRARY
int main(int argc,char **argv){
    if(argc<7)return 2;
    rnd.x=argc>11?atoi(argv[11]):1771;
    Pressure s;s.load(stoi(argv[1]),stoi(argv[2]),stoi(argv[3]),argv[4]);
    s.go(argv[5],atoi(argv[6]),argc>7?atof(argv[7]):.17,argc>8?atof(argv[8]):.52,argc>9?atof(argv[9]):.03,argc>10?atoi(argv[10]):15);
}
#endif
