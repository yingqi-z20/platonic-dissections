// Full tetrahedron heuristic with the six verified edge patterns and multi-site moves.
#define TETRA_LIBRARY
#include "tetra.cpp"
#include "triples.hpp"
struct Drive:Tetra {
    vector<Change> switches;
    int used=0,trials=0,phi=0;
    int hardcount(){return h(0)+h(1);}
    void create(int N,int phase,const string& start){
        Initial init("tmp/seed");n=N;phi=phase;
        int total=C3(n+3);V.resize(total);
        int size=total*11;
        adj.resize(size);mate.assign(size,OFF);seen.assign(size,0);parent.resize(size);q.resize(size);
        for(int g=0;g<24;g++)G[init.move[g].a][init.move[g].b-3]=g;
        for(int k=0;k<2;k++){holes[k].init(size);hard[k].init(size);}
        ifstream f("tmp/seed2");
        string patterns[4][4];
        for(int t=0;t<6;t++){
            int i,j;f>>i>>j;assert(f&&i>=0&&j<4&&i<j);
            string a;
            for(int k=0;k<107;k++){f>>a;patterns[i][j]+=a;}
            assert(patterns[i][j].size()==107*107*11*3);
        }
        ifstream input(start);assert(start.empty()||input);
        vector<array<char,3>> seed(total);
        int u=0;
        for(int x=0;x<=n;x++)for(int y=0;y<=n-x;y++)for(int z=0;z<=n-x-y;z++,u++){
            int r=n-x-y-z;
            Site &v=V[u];
            v={{x,y,z,r},min({x,y,z,r})<2 ? 0:-1,0,0};
            auto &buf=seed[u];
            if(start.empty()){
                int ord[4]={0,1,2,3};
                for(int i=1;i<4;i++)for(int j=i;j>0 && v.x[ord[j]]<v.x[ord[j-1]];j--)swap(ord[j],ord[j-1]);
                int c=(y+2*z+3*r+phase)%11;
                int i=min(ord[0],ord[1]),j=max(ord[0],ord[1]);
                auto &s=patterns[i][j];
                int it=((min(106,v.x[i])*107+min(106,v.x[j]))*11+c)*3;
                for(int a=0;a<3;a++)buf[a]=s[it+a];
            }else{
                input>>buf[0];if(buf[0]!='.')input>>buf[1]>>buf[2];assert(input);
            }
            v.type=buf[0]=='.';
            assert(v.fixed==-1||v.fixed==v.type);
            for(auto &m:init.move){
                int i=x+m.d[0],j=y+m.d[1],k=z+m.d[2];
                if(min({i,j,k,r+m.d[3]})<2)continue;
                int a=11*u+m.a,b=11*id(i,j,k)+m.b;
                adj[a].add(b);adj[b].add(a);
            }
            for(int a=0;a<11;a++)if((a>=3)==v.type)mate[11*u+a]=FREE;
        }
        assert(u==total);
        for(int t=0;t<total;t++){
            for(int k=0;k<11;k++)if(!adj[11*t+k].n){
                V[t].fixed=k<3;
                if(V[t].type!=V[t].fixed){
                    V[t].type=V[t].fixed;
                    for(int p=11*t;p<11*t+11;p++)mate[p]=(side(p)==V[t].type)?FREE:OFF;
                    seed[t].fill('?');
                }
            }
        }
        for(int t=0;t<total;t++){
            if(V[t].type)continue;
            for(int a=0;a<3;a++){
                int g=seed[t][a]-65,p=11*t+a;
                if(g<0||g>=24)continue;
                auto &m=init.move[g];assert(a==m.a);
                for(int j=0;j<adj[p].n;j++){
                    int b=adj[p].dst[j];
                    if(b%11==m.b && mate[b]==FREE){
                        mate[b]=p;mate[p]=b;break;
                    }
                }
            }
        }
        for(int p=0;p<size;p++)if(mate[p]==FREE)holes[side(p)].ins(p);
        cerr<<"N "<<N<<" sites "<<total<<" residual "<<count(0)<<" "<<count(1)<<" diff "<<balance()<<"\n";
        assert((count(0)-count(1))%11==0);
        switches=candidates(*this,phi);
        cerr<<"triple entries "<<switches.size()<<"\n";
    }
    void refresh(int limit){
        for(auto &s:hard)while(s.size())s.del(s.a.back());
        repair(limit);
        recheck(false);
    }
    void perform(int u){
        assert(V[u].fixed<0);move(u);V[u].type^=1;
    }
    int special(double temperature,double weight){
        if(balance()<=0)return 0;
        for(int attempt=0;attempt<12;attempt++){
            auto [z,a,b]=switches[rnd(switches.size())];
            if(V[z].type||!V[a].type||!V[b].type)continue;
            if(V[z].fixed>=0||V[a].fixed>=0||V[b].fixed>=0)continue;
            double L=loss(weight);
            perform(z);perform(a);perform(b);trials++;
            double d=loss(weight)-L;
            if(d>0 && rnd.uniform()>exp(-d/temperature)){
                undo();V[z].type=0;V[a].type=V[b].type=1;
            }else{commit();used++;}
            return 1;
        }
        return 0;
    }
    int nearby(int k,int taboo,int bound,int preferred=-1){
        Set &s=hard[k].size()?hard[k]:holes[k];
        if(!s.size())return -1;
        int p=preferred<0?s.sample():preferred;
        int sz=reach(p,false),choose=-1,n=0;
        for(int i=0;i<min(sz,bound);i++){
            int a=q[i],u=a/11;auto &z=adj[a];
            if(u!=taboo&&V[u].fixed<0 && rnd(++n)==0)choose=u;
            for(int j=0;j<z.n;j++){
                int b=z.dst[j];u=b/11;
                if(mate[b]==OFF&&u!=taboo&&V[u].fixed<0&&rnd(++n)==0)choose=u;
            }
        }
        return choose;
    }
    int fresh(int k,int from){
        int n=0,u=-1;
        for(int i=from;i<int(loghard.size());i++){
            auto [a,b]=loghard[i];
            if(side(a)==k&&hard[k].idx[a]>=0&&rnd(++n)==0)u=a;
        }
        return u;
    }
    void search2(double sec,double heat,double w,int lim,int mode){
        cap=lim;int tcap=lim;
        double t0=double(clock())/CLOCKS_PER_SEC,next=0,ck=0;
        int best=1e9,tabu=-1;long long iter=0,good=0;double bestL=1e10,backup=1e10;
        int interval=65536;
        for(;;iter++){
            if(iter%interval==0||!score()){
                int bound=(iter>0&&score()>3000)?192:800;
                if(hardcount()<50&&iter>0)bound=4000;
                if(hardcount()<8&&abs(balance())<4&&iter>0)bound=80000;
                refresh(bound);
                double now=double(clock())/CLOCKS_PER_SEC-t0;
                if(hardcount()<50&&abs(balance())<5&&cap<80) cap=80;
                if(hardcount()<10&&abs(balance())<3&&cap<180)cap=180;
                if(!hardcount()&&!balance()&&score()){
                    refresh(100000000);
                    if(score()&&cap<1200){cap*=2;recheck(false);}
                }
                if(loss(w)<bestL)bestL=loss(w);
                best=min(best,score());
                if(now>=next || !score() || now>sec){
                    cerr<<now<<" iter "<<iter<<" good "<<good<<" raw "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" diff "<<balance()<<" L "<<loss(w)<<" best "<<bestL<<" triple "<<used<<"/"<<trials<<" cap "<<cap<<"\n";
                    next=now+8;
                }
                if(!score()){save(prefix+".sol");cerr<<"solved\n";break;}
                if(now>=ck||now>sec){
                    if(loss(w)<=backup){
                        save(prefix+".tmp");rename((prefix+".tmp").c_str(),(prefix+".best").c_str());
                        backup=loss(w);
                    }
                    ck=now+35;
                }
                if(now>sec)break;
                interval=hardcount()>400?65536:hardcount()>80?32768:hardcount()>12?16384:4096;
            }else if(iter%(interval/4)==0)recheck(false);
            if(balance()>0 && rnd(9)==0 && special(heat,min(w,.78)))continue;
            int k=balance()>0;
            if(hardcount() && rnd(10))k=rnd(hardcount())>=h(0);
            int u=(rnd(10)<9?nearby(k,tabu,rnd(2)?12:3):pick(k,-1,5));
            if(u<0)continue;
            double e0=loss(w);
            int moved[12],n=0;int maxn=1;
            if(mode)maxn=(rnd(2)?1:2)+(rnd(3)?0:rnd(5));
            int last=-1;
            while(n<maxn && u>=0){
                int from=loghard.size();
                moved[n++]=u;perform(u);
                if(n>=maxn || loss(w)<e0 || (loss(w)==e0&&rnd(3)))break;
                k^=1;
                int p=fresh(k,from);
                last=u;
                if(p<0 || rnd(6)==0)u=pick(k,last,8);
                else u=nearby(k,last,12,p);
                for(int j=0;j<n;j++)if(moved[j]==u)u=-1;
            }
            double de=loss(w)-e0;
            if(de>0&&rnd.uniform()>exp(-de/heat)){
                undo();for(int j=0;j<n;j++)V[moved[j]].type^=1;
            }else {commit();good++;tabu=moved[0];}
        }
    }
};
#ifndef DRIVE_LIBRARY
int main(int argc,char **argv){
    if(argc<4){cerr<<"drive N prefix seconds [seed heat w cap mode phase resume]\n";return 2;}
    rnd.x=argc>4?atoll(argv[4]):1;
    Drive g;g.prefix=argv[2];g.create(atoi(argv[1]),argc>9?atoi(argv[9]):0,argc>10?argv[10]:"");
    g.search2(atof(argv[3]),argc>5?atof(argv[5]):.2,argc>6?atof(argv[6]):1.0,argc>7?atoi(argv[7]):27,argc>8?atoi(argv[8]):1);
}
#endif
