// Alternate Hall-defect repair with cancellations of groups of eleven.
#define STRATA_LIBRARY
#include "strata.cpp"
struct Tide:Strata{
    double bias,barrier;
    int drop(int k,int budget,int grow){
        auto&w=wanted[k][0];int got=0;cap=budget;
        for(int j=w.size()-1;j>=0&&diff()*(2*k-1)>0;j--){
            swap(w[j],w[rnd(j+1)]);int u=w[j];
            int prior=count(k^1);int hard0=h(k^1);
            change(u);int loss=count(k^1)-prior;
            if(!loss||(loss<=grow&&h(k^1)<=hard0)){
                commit();got++;
            }else{undo();V[u].type^=1;}
        }
        return got;
    }
    inline double extra(int p){
        auto &x=V[p/11];int d=N-x.x[v];
        return barrier*max(0.,1.-d/36.);
    }
    double E2(){
        int d=count(1)-count(0)+h(0)-h(1);
        return hc()+weight*abs(d)/11.+limiter*(min(count(1)-h(1),count(0)-h(0)))+bias*d/11.;
    }
    int move(double temp){
        int k=rnd(hc()+5)>=h(0);if(!count(k))k=1-k;
        if(diff()&&rnd(8)==0)k=diff()>0;
        int root=h(k)&&rnd(14)?hard[k][rnd(h(k))]:holes[k][rnd(count(k))];
        int u=pick(k,tabu,rnd(3)?7:25,root);if(u<0)return 0;
        int path[28],n=0;
        double e0=E2(),cost=0;
        int lim=1+rnd(2)+(rnd(2)?0:rnd(15));
        while(n<lim&&u>=0){
            int from=logH.size();
            path[n++]=u;change(u);
            for(size_t i=from;i<logH.size();i++)cost+=(logH[i].second?-1:1)*extra(logH[i].first);
            double delta=E2()+cost-e0;
            if(n==lim||delta<0||(delta==0&&rnd(3))||delta>6.1)break;
            k=V[u].type;
            int p=fresh(k,from);if(p<0&&rnd(2))break;
            u=pick(k,u,12,p);
            if(find(path,path+n,u)!=path+n)break;
        }
        double de=E2()+cost-e0;
        if(de>0&&rnd.uniform()>exp(-de/temp)){
            undo();for(int i=0;i<n;i++)V[path[i]].type^=1;return 0;
        }
        commit();tabu=path[0];return 1;
    }
    void runT(string path,int seconds,double temp,double w,double lim,int limit,double push){
        double t0=sec(),best=1e30,ck=0;long long it=0,good=0;
        weight=w;limiter=lim;barrier=push;
        for(int turn=0;;turn++){
            cap=limit;scan();
            double e=hc()+.014*total();
            double t=sec()-t0;
            int shallow=0;for(auto&a:hard)for(int p:a)shallow+=N-V[p/11].x[v]<25;
            cerr<<"pass "<<turn<<" t "<<t<<" it "<<it<<" good "<<good<<" holes "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" shallow "<<shallow<<" score "<<e<<" best "<<best<<"\n";
            if(e<best){output(path+".best");best=e;status(path,150);}
            if(!total()||t>=seconds)break;
            int delta=diff();
            if(abs(delta)>4){
                int got=drop(delta>0,500,1);
                if(got<4)got+=drop(delta>0,2500,2);
                cerr<<"accepted "<<got<<"\n";
            }
            cap=limit;refresh(cap);
            bias=delta>0?.03:delta<0?-.03:0.;
            int len=turn%4==3?38:78;
            double T=temp*(turn%4==3?1.15:turn%4==2?.94:1.);
            for(int z=0;z<len&&total()&&sec()-t0<seconds;z++){
                for(int j=0;j<8192&&total();j++,it++)good+=move(T);
                refresh(cap);
                if(sec()-t0>=ck){
                    cerr<<"t "<<sec()-t0<<" holes "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" cost "<<E2()<<"\n";
                    ck=sec()-t0+5;
                }
            }
        }
        output(path+".last");
    }
};
int main(int argc,char**argv){
    assert(argc>=10);cin.tie(nullptr);ios::sync_with_stdio(false);
    rnd.x=argc>10?atoi(argv[10]):7751;Tide z;z.build(stoi(argv[1]),argv[2]);
    z.runT(argv[3],stoi(argv[4]),atof(argv[5]),atof(argv[6]),atof(argv[7]),stoi(argv[8]),atof(argv[9]));
}
