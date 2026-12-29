// Compact partial packings: every step keeps all protected positions covered.
// An unfilled A-position costs 8 chambers, a B-position 3.
#define SHELF_LIBRARY
#include "shelf.cpp"
struct Polish:Shelf{
    int gaps(){return 8*count(0)+3*count(1);}
    bool pivot(int u,int n){
        Site&v=V[u];assert(v.fixed<0);int k=v.type;v.type^=1;
        int pp[11],t=0;
        for(int p=11*u;p<11*u+11;p++){
            if(side(p)==k){
                if(mate[p]>=0){pp[t++]=mate[p];set(mate[p],-2);}
                set(p,OFF);
            }else{pp[t++]=p;set(p,-2);}
        }
        int at=rnd(t);
        for(int i=0;i<t;i++){
            int p=pp[(i+at)%t];if(freep(p))reach(p,n,true);
        }
        for(int i=0;i<t;i++)if(freep(pp[i])&&!port(pp[i])){
            route(pp[i],n*2,false);
            if(freep(pp[i]))return false;
        }
        return true;
    }
    void greedy(int cap0){
        cap=cap0;refresh(cap);
        assert(!un(0)&&!un(1));
    }
    int attempt(int budget,int allow){
        int k=rnd(total()+hc())>=count(0)+h(0);
        int p=h(k)&&rnd(3)?hard[k][rnd(h(k))]:holes[k][rnd(count(k))];
        int u=aim(k,p,tabu);
        if(u<0)return 0;
        int g=gaps();
        if(pivot(u,budget)){
            int z=gaps()-g;assert(z%11==0);
            if(z<0||(!z&&rnd(3)==0)||(z==11&&allow&&rnd(allow)==0)){
                commit();tabu=u;return 1;
            }
        }
        undo();V[u].type=k;
        return 0;
    }
    void climb(string path,int secmax,int limit){
        double t0=sec(),next=0;
        int best=1<<30,won=0;
        assert(!un(0)&&!un(1));
        int steps=0;
        for(int epoch=0;;epoch++){
            greedy(epoch%20==0?limit*8:limit);
            bool end=secmax<=0?epoch>=-secmax:sec()-t0>=secmax;
            if(end||sec()-t0>=next||!total()){
                cerr<<"t "<<sec()-t0<<" epoch "<<epoch<<" it "<<steps<<" won "<<won<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" gaps "<<gaps()<<"\n";
                if(gaps()<best){best=gaps();output(path+".best");}
                next=sec()-t0+4;
            }
            if(end||!total())break;
            for(int i=0;i<8192&&total();i++,steps++){
                int budget=limit*(rnd(8)?1:6);
                won+=attempt(budget,epoch%40>=32?22:0);
            }
        }
        global(45);drain(0);drain(1);
        assert(!un(0)&&!un(1));
        output(path+".last");cerr<<"final "<<gaps()<<"\n";
    }
};
#ifndef POLISH_LIBRARY
int main(int argc,char**argv){
    assert(argc>=8);cin.tie(nullptr);ios::sync_with_stdio(false);
    Polish p;p.build(stoi(argv[1]),argv[2]);p.open(stoi(argv[4]),stoi(argv[5]),stoi(argv[7]));
    if(argc>8)rnd.x=stoi(argv[8]);
    p.climb(argv[3],stoi(argv[6]),stoi(argv[7]));
}
#endif
