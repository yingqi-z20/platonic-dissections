// Annealing with caps on small alternating sets, corrected by exact matching.
#define TRANSFER_LIBRARY
#include "transfer.cpp"
struct Coupled:Transfer{
    vector<signed char> pay;
    vector<pair<int,int>> assign;
    int reset=0,accepted=0;long long tries=0;double beta,noise;
    int cost(int p){
        if(hardpos[p]>=0)return side(p);
        int sz=reach(p,cap,false);
        if(sz<=cap)return side(p);
        int dest=2-side(p),n=0;
        for(int j=1;j<sz;j++)if(sig[que[j]]==dest)n++;
        return side(p)-(n>=min(5,sz/5));
    }
    void prices(){
        if(pay.empty())pay.assign(11*M,0);
        reset=0;
        for(int k=0;k<2;k++)for(int p:holes[k])
            reset+=pay[p]=cost(p);
    }
    int transport(){
        assign.clear();
        int d=0;
        for(auto [p,old]:logM){
            if(old<OFF)d-=pay[p];
            if(freep(p)&&old>=OFF){
                bool found=false;
                for(auto [q,r]:assign)if(p==q){found=true;break;}
                if(found)continue;
                int t=cost(p);d+=t;assign.emplace_back(p,t);
            }
        }
        return d;
    }
    int trial(){
        int k=rnd(hc()+1)>=h(0);if(!count(k))k=1-k;
        int root=h(k)?hard[k][rnd(h(k))]:holes[k][rnd(count(k))];
        if(k&&rnd(33)==0)root=holes[k][rnd(count(k))];
        int u=pick(k,tabu,rnd(3)?7:20,root);
        if(u<0)return 0;
        int path[20],n=0;
        int oldH=hc(),oldB=count(1),oldA=count(0);
        int lim=1+rnd(2)+(rnd(2)?0:rnd(12));
        while(n<lim&&u>=0){
            int from=logH.size();
            path[n++]=u;change(u);
            if(n==lim||hc()<oldH||(hc()==oldH&&rnd(3))||hc()>oldH+4)break;
            k=V[u].type;
            int p=fresh(k,from);
            if(p<0&&rnd(3))break;
            u=pick(k,u,11,p);
            for(int j=0;j<n;j++)if(path[j]==u)u=-1;
        }
        double thresh=noise*(-log(rnd.uniform()+1e-30));
        if(hc()-oldH<2.0+thresh){
            int d=transport();
            double delta=hc()-oldH+beta*d+.022*(count(1)-oldB)+.003*(count(0)-oldA);
            if(delta<=thresh){
                for(auto [p,t]:assign)pay[p]=t;
                reset+=d;
                commit();tabu=path[0];accepted++;return 1;
            }
        }
        undo();for(int j=0;j<n;j++)V[path[j]].type^=1;
        return 0;
    }
    void goC(string path,int seconds,int lim,double wt,double temp,int block){
        cap=lim;double start=sec(),best=1e30;
        double lastsave=-90;
        for(int r=0;;r++){
            global(12);mark();
            double val=hc()+.14*count(1);
            cerr<<"ROUND "<<r<<" t "<<sec()-start<<" steps "<<tries<<" good "<<accepted<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" val "<<val<<"\n";
            if(val<best){best=val;dump(path+".best");status(path,3000);}
            if(sec()-lastsave>=55){dump(path+".ck");lastsave=sec();}
            if(sec()-start>=seconds||(!hc()&&!count(1)))break;
            double phase=(r%4==0?.82:r%4==3?1.22:1.);
            beta=wt*phase;
            noise=temp*(r%5==4?1.18:1.);
            prices();
            for(int j=0;j<block&&total();j++,tries++){
                if(j%7000==6999){refresh(cap);prices();}
                trial();
            }
            cerr<<"prior transport "<<reset<<" hard "<<hc()<<"\n";
        }
        dump(path+".last");
    }
};
#ifndef COUPLED_LIBRARY
int main(int argc,char **argv){
    if(argc<11)return 2;
    rnd.x=argc>11?atoll(argv[11]):31415;
    Coupled s;s.load(stoi(argv[1]),stoi(argv[2]),stoi(argv[3]),argv[4]);
    s.goC(argv[5],atoi(argv[6]),atoi(argv[7]),atof(argv[8]),atof(argv[9]),atoi(argv[10]));
}
#endif
