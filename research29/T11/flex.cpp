// Separated penalties for small Hall obstructions and global imbalance.
#define LIBRARY
#include "match.cpp"
struct Flex:Graph {
    Set hard[2];
    int cap;
    vector<pair<int,int>> logmate;
    vector<pair<int,bool>> loghard;
    void rate(int p,bool isbad){
        Set &r=hard[side(p)];bool old=r.idx[p]>=0;
        if(old==isbad)return;
        loghard.emplace_back(p,old);
        if(isbad)r.ins(p);else r.del(p);
    }
    void set(int p,int m){
        int old=mate[p];if(m==old)return;
        logmate.emplace_back(p,old);mate[p]=m;
        Set &h=holes[side(p)];
        if(old==FREE){h.del(p);rate(p,false);}
        if(m==FREE)h.ins(p);
    }
    void undo(){
        for(auto it=logmate.rbegin();it!=logmate.rend();++it){
            auto [p,old]=*it;
            auto &h=holes[side(p)];
            if(mate[p]==FREE)h.del(p);
            if(old==FREE)h.ins(p);
            mate[p]=old;
        }
        for(auto it=loghard.rbegin();it!=loghard.rend();++it){
            auto [p,old]=*it;auto &h=hard[side(p)];
            if(old)h.ins(p);else h.del(p);
        }
        loghard.clear();logmate.clear();
    }
    void commit(){logmate.clear();loghard.clear();}
    int reach(int p,bool use=true){
        assert(mate[p]==FREE);
        q[0]=p;seen[p]=++nr;parent[p]=-1;int tail=1;
        for(int i=0;i<tail && i<cap;i++){
            int a=q[i];auto &s=adj[a];
            for(int j=0;j<s.n;j++){
                int b=s.dst[j],v=mate[b];
                if(v==FREE && use){
                    while(a>=0){
                        int next=mate[a];set(a,b);set(b,a);
                        b=next;a=parent[a];
                    }
                    return 0;
                }
                if(v>=0 && seen[v]!=nr){
                    seen[v]=nr;parent[v]=a;q[tail++]=v;
                }
            }
        }
        if(use)rate(p,tail<=cap);
        return tail;
    }
    void recheck(bool full){
        commit();
        if(full){
            for(int k=0;k<2;k++)while(hard[k].size())hard[k].del(hard[k].a.back());
            repair((V.size()>150000 && score()>30)?(score()>500?256:2000):100000000);
        }
        for(int k=0;k<2;k++)for(int i=count(k)-1;i>=0;i--)reach(holes[k].a[i]);
        commit();
    }
    int move(int u){
        auto &v=V[u];int k=v.type;
        int pending[11],r=0;
        for(int p=11*u;p<11*u+11;p++){
            if(side(p)==k){
                int b=mate[p];
                if(b>=0){set(b,FREE);pending[r++]=b;}
                set(p,OFF);
            }else{set(p,FREE);pending[r++]=p;}
        }
        for(int j=0;j<r;j++)reach(pending[j]);
        return r;
    }
    int pick(int k,int tabu,int bound){
        Set &s=(hard[k].size() && (count(k)<=count(1-k)+11 || rnd(5)<2))?hard[k]:holes[k];
        if(!s.size())return -1;
        int p=s.sample(),sz=reach(p,false),choose=-1,n=0;
        for(int i=0;i<min(sz,bound);i++){
            int a=q[i],u=a/11;auto &z=adj[a];
            if(u!=tabu&&V[u].fixed<0 && rnd(++n)==0)choose=u;
            for(int j=0;j<z.n;j++){
                int b=z.dst[j];u=b/11;
                if(mate[b]==OFF && u!=tabu&&V[u].fixed<0 && rnd(++n)==0)choose=u;
            }
        }
        return choose;
    }
    int h(int k){return hard[k].size();}
    int balance(){return (count(1)-count(0))/11;}
    double loss(double w){
        int delta=count(1)-count(0)+h(0)-h(1);
        return h(0)+h(1)+w*abs(delta)/11.;
    }
    void search(double sec,double heat,double w,int lim,int mode){
        for(auto &s:hard)s.init(mate.size());
        cap=lim;
        double t0=double(clock())/CLOCKS_PER_SEC,next=0;
        int best=1e9,tabu=-1,nowrite=0;long long iter=0,good=0;
        double bestL=1e10;
        for(;;iter++){
            if(iter%(score()>3000?65536:score()>200?16384:4096)==0||!score()||((iter%1024==0)&&!h(0)&&!h(1)&&balance()==0)){
                recheck(true);
                if(score() && !h(0)&&!h(1)&&balance()==0&&cap<1024){cap*=2;recheck(false);}
                if(score()>16 && cap>lim && (h(0)+h(1))>7)cap=max(lim,cap/2);
                if(score()<best){if(score()<100||best-score()>=max(1,best/50)||nowrite++>25){save(prefix+".best");nowrite=0;}best=score();}
                double now=double(clock())/CLOCKS_PER_SEC-t0;
                if(now>=next){
                    cerr<<now<<" iter "<<iter<<" good "<<good<<" actual "<<count(0)<<" "<<count(1)<<" best "<<best<<" hard "<<h(0)<<" "<<h(1)<<" diff "<<balance()<<" cost "<<loss(w)<<" best "<<bestL<<"\n";
                    next=now+min(4.,max(.35,sec/15));
                }
                if(!score()){save(prefix+".sol");cerr<<"solved in "<<now<<"s\n";break;}
                if(now>sec)break;
            }else if(iter%(score()>3000?16384:score()>200?4096:256)==0)recheck(false);
            if(loss(w)<bestL){bestL=loss(w);if(bestL<10 ||iter%4096==0)save(prefix+".low");}
            double e0=loss(w);
            int k=(count(0)<count(1));
            if(h(0)+h(1)>0 && rnd.uniform()<.83) k=(rnd(h(0)+h(1))>=h(0));
            int u=pick(k,rnd(3)==0?-1:tabu,rnd(2)?10:3);
            if(u<0)continue;
            move(u);
            V[u].type^=1;
            int v=-1;
            if(mode && (mode==2?rnd(2):rnd(3))){
                v=pick(1-k,u,8);
                if(v>=0){move(v);V[v].type^=1;}
            }
            double de=loss(w)-e0;
            if(de>0&&rnd.uniform()>exp(-de/heat)){
                undo();V[u].type^=1;if(v>=0)V[v].type^=1;
            }else {commit();good++;tabu=u;}
        }
    }
};
#ifndef TETRA
int main(int argc,char **argv){
    if(argc<4){cerr<<"flex input prefix seconds [seed heat w lim mode resume]\n";return 2;}
    rnd.x=argc>4?atoll(argv[4]):1;
    Flex g;g.prefix=argv[2];g.read(argv[1],argc>9?argv[9]:"");
    g.search(atof(argv[3]),argc>5?atof(argv[5]):.29,argc>6?atof(argv[6]):.83,argc>7?atoi(argv[7]):25,argc>8?atoi(argv[8]):0);
}
#endif
