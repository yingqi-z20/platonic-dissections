// Use both A- and B-terminals. The first objective is simultaneous coverage
// outside a progressively smaller open set. Exact ray tests follow separately.
#define PORTS_LIBRARY
#include "ports.cpp"
struct Shelf:Ports{
    vector<int> cost;
    int core,depth,turn=0;
    bool onlyB=false;
    bool openSlot(int p){return port(p)&&(!onlyB||side(p));}
    int fee(int p){return !side(p)&&onlyB&&port(p)?100:cost[p/11];}
    int open(int x,int y,int z){
        onlyB=y<0;y=abs(y);core=x;depth=y;cap=z;
        cost.resize(M);init(y,x);
        for(int u=0;u<M;u++){
            auto t=point(u);
            cost[u]=region[u]?0:100+max(2*(y-lo(t)),(x-rad(t))/2);
        }
        return 0;
    }
    // Try for an augmenting path or move the opening to a permitted site.
    void route(int p,int limit,bool relocate){
        if(!freep(p))return;
        if(openSlot(p)){rate(p,false);return;}
        rolltag();
        que[0]=p;tag[p]=stamp;par[0]=-1;int tail=1,loc=0;
        int best=fee(p),end=-1,into=-1;
        for(int i=0;i<tail&&i<limit;i++){
            int a=que[i];
            for(int j=0;j<deg(a);j++){
                int b=neighbor(a,j);if(b<0)continue;
                int m=mate[b];if(m==OFF)continue;
                if(m<OFF){end=i;into=b;goto shift;}
                if(tag[m]==stamp)continue;
                tag[m]=stamp;que[tail]=m;par[tail]=i;
                int w=fee(m);
                if(w<best){
                    if(!w){
                        set(m,-2);end=i;into=b;goto shift;
                    }
                    best=w;loc=tail;
                }
                tail++;
            }
        }
        if(!relocate||!loc){rate(p,true);return;}
        end=par[loc];into=mate[que[loc]];set(que[loc],-2);rate(que[loc],true);
        shift:
        while(end>=0){
            int a=que[end],b=mate[a];
            set(a,into);set(into,a);into=b;end=par[end];
        }
    }
    void twist(int u){
        auto&v=V[u];assert(v.fixed<0);int k=v.type;v.type^=1;
        int pp[11],n=0;
        for(int p=11*u;p<11*u+11;p++){
            if(side(p)==k){
                if(mate[p]>=0){pp[n++]=mate[p];set(mate[p],-2);}
                set(p,OFF);
            }else{pp[n++]=p;set(p,-2);}
        }
        for(int i=0;i<n;i++)route(pp[i],cap,false);
    }
    void renew(int limit,bool all=false){
        for(int k:{0,1}){
            vector<int> buf=all?holes[k]:hard[k];
            for(int p:buf)if(freep(p)){route(p,limit,true);commit();}
        }
        if(all)assert(h(0)==(onlyB?count(0):un(0))&&h(1)==un(1));
    }
    int aim(int k,int p,int skip){
        int work=rnd(5)?6:24, n=reach(p,work,false),take=-1,num=0;
        auto choose=[&](int u){
            if(V[u].fixed<0&&V[u].type==k&&u!=skip&&rnd(++num)==0)take=u;
        };
        for(int i=0;i<min(n,work);i++){
            int a=que[i];choose(a/11);
            for(int j=0;j<deg(a);j++){
                int b=neighbor(a,j);
                if(b>=0&&mate[b]==OFF)choose(b/11);
            }
        }
        return take;
    }
    int eval(int from){
        int x=0;
        for(int j=from;j<int(logH.size());j++){
            auto [p,old]=logH[j];x+=fee(p)*(old?-1:1);
        }
        return x;
    }
    int iter(int temperature,int penalty){
        int k=rnd(hc())>=h(0);
        int p=hard[k][rnd(h(k))];route(p,cap,false);commit();if(!freep(p))return 1;
        int u=aim(k,p,tabu);
        if(u<0)return 0;
        int path[16],n=0;
        int before=total();
        int lim=1+rnd(2)+(rnd(2)?0:rnd(12)),delta=0;
        while(u>=0&&n<lim){
            int from=logH.size();
            path[n++]=u;twist(u);
            delta+=eval(from);
            if(n==lim||delta<0||(delta==0&&rnd(3))||delta>610)break;
            k=V[u].type;int q=fresh(k,from);
            if(q<0)break;
            u=aim(k,q,u);
            if(find(path,path+n,u)!=path+n)break;
        }
        delta+=(total()-before)*penalty;
        if(delta>0&&rnd.uniform()>exp(-double(delta)/temperature)){
            undo();for(int i=0;i<n;i++)V[path[i]].type^=1;
            return 0;
        }
        commit();tabu=path[0];return 1;
    }
    void runS(string path,int tm,int T,int price){
        double t0=sec();long long tried=0,won=0;int best=1<<30;
        renew(1500,true);
        double next=0;
        for(int epoch=0;;epoch++){
            if(epoch%20==0||hc()<10)renew(800);
            if(sec()-t0>=next||!hc()||sec()-t0>=tm){
                int c=0;for(auto &v:hard)for(int p:v)c+=fee(p);
                cerr<<"t "<<sec()-t0<<" it "<<tried<<" won "<<won<<" open "<<count(0)<<" "<<count(1)<<" failed "<<h(0)<<" "<<h(1)<<" cost "<<c<<"\n";
                if(c<best){best=c;output(path+".best");}
                next=sec()-t0+3;
            }
            if(sec()-t0>=tm||!hc())break;
            int t=T+(epoch/16%4==3?6:0);
            for(int i=0;i<8192&&hc();i++,tried++)won+=iter(t,price);
            renew(cap*2);
        }
        renew(3000,true);output(path+".last");
        cerr<<"final failed "<<h(0)<<" "<<h(1)<<"\n";
    }
};
#ifndef SHELF_LIBRARY
int main(int argc,char**argv){
    assert(argc>=10);ios::sync_with_stdio(false);cin.tie(nullptr);
    Shelf p;p.build(stoi(argv[1]),argv[2]);
    p.open(stoi(argv[5]),stoi(argv[6]),stoi(argv[7]));
    if(argc>10)rnd.x=stoi(argv[10]);
    p.runS(argv[3],stoi(argv[4]),stoi(argv[8]),stoi(argv[9]));
}
#endif
