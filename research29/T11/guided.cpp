// Focused repair, using activation triples on the two walls as needed.
#define SPARSE_LIBRARY
#include "sparse.cpp"
struct Guided:Fast {
    bool targetFirst;
    double w,heat;
    int setback=0;
    double energy(){
        int v=diff();
        return hc()+(v<0?-v*1.15:v*w);
    }
    int chooseSite(int k,int avoid,int root=-1){
        if(root<0){
            if(!h(k))return -1;
            root=hard[k][rnd(h(k))];
        }
        return pick(k,avoid,rnd(3)?12:4,root);
    }
    bool walk(){
        int k=diff()>0;
        if(hc()&&(!diff()||rnd(20)))k=rnd(hc())>=h(0);
        int u=chooseSite(k,tabu);
        if(u<0)u=pick(k,-1,8);
        if(u<0)return false;
        int path[10],n=0;
        double e0=energy();
        int lim=1+rnd(2)+(rnd(2)?0:rnd(7));
        while(n<lim&&u>=0){
            int from=logH.size();
            path[n++]=u;change(u);
            if(n==lim||energy()<e0||(energy()<=e0+.02&&rnd(3)))break;
            k^=1;
            int p=fresh(k,from);
            u=chooseSite(k,u,p);
            for(int j=0;j<n;j++)if(path[j]==u)u=-1;
        }
        double de=energy()-e0;
        if(de>.00001&&rnd.uniform()>exp(-de/heat)){
            undo();
            for(int j=0;j<n;j++)V[path[j]].type^=1;
            return false;
        }
        commit();tabu=path[0];return true;
    }
    int proposals(int root,int path[],int len,int*out,int maxn){
        int sz=reach(root,min(cap,40),false),n=0;
        auto put=[&](int u){
            if(V[u].fixed>=0||n==maxn)return;
            for(int j=0;j<len;j++)if(path[j]==u)return;
            for(int j=0;j<n;j++)if(out[j]==u)return;
            int i=rnd(n+1);
            if(i!=n)out[n]=out[i];
            out[i]=u;n++;
        };
        for(int i=0;i<min(40,sz)&&n<maxn;i++){
            int p=que[i]; put(p/11);
            for(int j=0;j<deg(p);j++){
                int b=neighbor(p,j);
                if(b>=0&&mate[b]==OFF)put(b/11);
            }
        }
        return n;
    }
    void rollback(int m,int h){
        while(int(logM.size())>m){
            auto [p,old]=logM.back();logM.pop_back();
            if(freep(p))delfree(p);
            if(old<OFF)addfree(p);else mate[p]=old;
        }
        while(int(logH.size())>h){
            auto [p,old]=logH.back();logH.pop_back();changeH(p,old);
        }
    }
    int paths[12],fuel;double targetEnergy;
    bool visit(int root,int dep,int maxDepth){
        if(dep==maxDepth||fuel<=0)return false;
        int out[30],n=proposals(root,paths,dep,out,30);
        for(int j=0;j<n&&fuel>0;j++){
            fuel--;
            int u=out[j],ml=logM.size(),hl=logH.size();
            paths[dep]=u;
            change(u);
            if(energy()<=targetEnergy)return true;
            if(energy()<=targetEnergy+3.1){
                int p=fresh(V[u].type,hl);
                if(p>=0&&visit(p,dep+1,maxDepth))return true;
            }
            rollback(ml,hl);
            V[u].type^=1;
        }
        return false;
    }
    bool focus(){
        if(!hc())return false;
        int k=rnd(hc())>=h(0),p=hard[k][rnd(h(k))];
        fuel=25+rnd(65);targetEnergy=energy()+(rnd(4)?-.000001:.000001);
        if(visit(p,0,3+rnd(4))){commit();return true;}
        return false;
    }
    void status(string pre,int detail){
        ofstream f(pre+".holes");
        for(int k=0;k<2;k++){
            vector<int> dist(6);int samples=0;
            for(int p:hard[k]){
                int u=p/11;auto x=V[u].x;
                int size=reach(p,cap,false);
                int j=0;while(j<5&&size>(1<<(j*2)))j++;dist[j]++;
                if(samples++<detail)f<<k<<' '<<p%11<<' '<<x[0]<<' '<<x[1]<<' '<<x[2]<<' '<<x[3]<<' '<<size<<'\n';
            }
            cerr<<"side "<<k<<" by reach";
            for(int a:dist)cerr<<' '<<a;
            cerr<<"\n";
        }
    }
    void research(string pre,double duration,double temp,double price,int lim,int mode){
        cap=lim;w=price;heat=temp;
        double t0=sec(),logtime=0,lastGlobal=t0,lastBest=1e20,stagnant=0;
        long long it=0,good=0,dfs=0;
        if(mode==2){global();lastGlobal=sec();}
        else refresh(420);
        int rounds=0;
        double lastSave=-100;
        while(true){
            if(!total()){save(pre+".sol");cerr<<"SOLVED "<<sec()<<"\n";return;}
            if(!hc()&&abs(diff())<2&&total()){
                global();lastGlobal=sec();rounds++;
                if(!total())continue;
                if(!hc()&&!diff()&&cap<5000){cap*=2;refresh(cap);}
            }
            if(sec()-lastGlobal>(rounds==0?115:210)&&total()>max(1500,20*hc())){
                global(6);lastGlobal=sec();rounds++;
                if(!total())continue;
            }
            if(sec()>logtime||sec()-t0>duration){
                cerr<<"t "<<sec()<<" iter "<<it<<" good "<<good<<" focus "<<dfs<<" raw "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" diff "<<diff()<<" E "<<energy()<<" moves "<<switches<<"/"<<trials<<" cap "<<cap<<"\n";
                logtime=sec()+12;
                status(pre,2000);
            }
            if(sec()-lastSave>65||sec()-t0>duration){
                if(energy()<lastBest){
                    save(pre+".best");lastBest=energy();stagnant=sec();
                }
                save(pre+".last");lastSave=sec();
            }
            if(sec()-t0>duration)return;
            int chunk=hc()>300?50000:hc()>50?20000:hc()>10?8000:2000;
            if(total()>10000)chunk=max(chunk,40000);
            if(total()<2000&&cap>100)chunk=min(chunk,4000);
            bool stall=stagnant>0&&sec()-stagnant>100;
            heat=temp*(stall?1.12:1.);
            for(int j=0;j<chunk&&total();j++,it++){
                if(diff()>0&&rnd(5)==0)special(.070,min(.58,w));
                else if(hc()&&rnd(hc()>300?100:hc()>50?52:25)==0)dfs+=focus();
                else good+=walk();
            }
            if(hc()<100&&abs(diff())<25&&cap<64)cap=64;
            if(hc()<25&&abs(diff())<8&&cap<128)cap=128;
            if(hc()<6&&abs(diff())<3&&cap<256)cap=256;
            refresh(max(cap,128));
        }
    }
};
#ifndef GUIDED_LIBRARY
int main(int argc,char **argv){
    if(argc<4)return 2;
    rnd.x=argc>4?atoll(argv[4]):313;
    Guided solver;solver.generate(atoi(argv[1]),argc>9?atoi(argv[9]):0,argc>10?argv[10]:"");
    solver.research(argv[2],atof(argv[3]),argc>5?atof(argv[5]):.18,argc>6?atof(argv[6]):.82,argc>7?atoi(argv[7]):34,argc>8?atoi(argv[8]):1);
}
#endif
