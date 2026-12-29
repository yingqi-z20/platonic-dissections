// Sparse single-threaded T11 solver. Certificates are checked separately.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
#include "triples.hpp"
static double sec(){return double(clock())/CLOCKS_PER_SEC;}
struct Random {
    uint64_t x;
    inline uint64_t roll(){ x^=x<<13;x^=x>>7;x^=x<<17;return x; }
    int operator()(int n){return uint32_t(roll())*uint64_t(n)>>32;}
    double uniform(){return double(roll()>>11)*0x1p-53;}
} rnd{123};
struct Site{
    int16_t x[4];
    int8_t type,fixed;
};
struct Fast{
    static constexpr int OFF=-1, INF=100000000, MAX_LOCAL=200000;
    int N,M,phi;
    struct Step{int d[4],a,b;};
    Step step[24];
    int slotEdge[11][8],sg[3][8],offset[11][8],target[11][8];
    struct Neigh{int id[24];};
    vector<Neigh> adj;
    vector<Site> V;
    vector<int> mate,tag,hardpos;
    vector<int> holes[2],hard[2];
    vector<int> que,par;
    int stamp=0;
    vector<Change> changes;
    vector<pair<int,int>> logM,logH;
    int cap=30;
    static int comb(int n){return int(1LL*n*(n-1)*(n-2)/6);}
    int id(int i,int j,int k)const{
        return M-comb(N-i+3)+j*(2*(N-i)+3-j)/2+k;
    }
    static inline int side(int p){return p%11>=3;}
    int count(int k){return int(holes[k].size());}
    int h(int k){return int(hard[k].size());}
    int hc(){return h(0)+h(1);}
    int diff(){return (count(1)-count(0))/11;}
    int total(){return count(0)+count(1);}
    bool freep(int p){return mate[p]<OFF;}
#ifdef WATCH_PORTS
    vector<char> socket;int inports=0;
#endif
    void addfree(int p){
#ifdef WATCH_PORTS
        if(!socket.empty())inports+=socket[p];
#endif
        auto &v=holes[side(p)];
        mate[p]=-2-int(v.size());v.push_back(p);
    }
    void delfree(int p){
#ifdef WATCH_PORTS
        if(!socket.empty())inports-=socket[p];
#endif
        auto &v=holes[side(p)];
        int i=-2-mate[p];assert(i>=0&&v[i]==p);
        v[i]=v.back();mate[v.back()]=-2-i;v.pop_back();
    }
    void changeH(int p,bool add){
        auto &v=hard[side(p)];
        if(add){hardpos[p]=int(v.size());v.push_back(p);}
        else{int i=hardpos[p];assert(i>=0&&v[i]==p);v[i]=v.back();hardpos[v.back()]=i;v.pop_back();hardpos[p]=-1;}
    }
    void rate(int p,bool bad){
        bool old=hardpos[p]>=0;if(old==bad)return;
        logH.emplace_back(p,old);changeH(p,bad);
    }
    void set(int p,int m){
        int old=mate[p];if(old==m)return;
        logM.emplace_back(p,old);
        if(old<OFF){delfree(p);rate(p,false);}
        if(m<OFF)addfree(p);else mate[p]=m;
    }
    void commit(){logM.clear();logH.clear();}
    void undo(){
        for(auto it=logM.rbegin();it!=logM.rend();++it){
            auto [p,old]=*it;
            if(freep(p))delfree(p);
            if(old<OFF)addfree(p);else mate[p]=old;
        }
        for(auto it=logH.rbegin();it!=logH.rend();++it)changeH(it->first,it->second);
        commit();
    }
    void generate(int n,int phase,string file){
        N=n;M=comb(n+3);phi=phase;assert(M<180000000);
        ifstream in("tmp/seed");assert(in);
        Step unique[12];int nd=0,deg[11]={};
        for(int g=0;g<24;g++){
            auto &s=step[g];
            for(int &x:s.d)in>>x;
            in>>s.a>>s.b;
            int t=0;while(t<nd&&!equal(s.d,s.d+4,unique[t].d))t++;
            if(t==nd)unique[nd++]=s;
            int l=s.a,r=s.b;
            sg[l][r-3]=g;
            for(int k:{l,r}){
                int j=deg[k]++;
                slotEdge[k][j]=g;
                offset[k][j]=t+12*(k>=3);
                target[k][j]=l+r-k;
            }
        }
        assert(nd==12);
        string patterns[4][4];
        ifstream f("tmp/seed2");
        for(int s=0;s<6;s++){
            int i,j;f>>i>>j;assert(f&&i>=0&&j<4&&i<j);
            string a;for(int k=0;k<107;k++){f>>a;patterns[i][j]+=a;}
            assert(patterns[i][j].size()==107*107*33);
        }
        ifstream input(file);assert(file.empty()||input);
        adj.resize(M);V.resize(M);mate.assign(11*M,OFF);tag.resize(11*M);hardpos.assign(11*M,-1);
        que.resize(8*MAX_LOCAL+12);par.resize(que.size());
        vector<array<char,3>> seed(M);int p=0;
        for(int x=0;x<=n;x++)for(int y=0;y<=n-x;y++)for(int z=0;z<=n-x-y;z++,p++){
            assert(id(x,y,z)==p);
            int r=n-x-y-z;
            auto &v=V[p];
            v.x[0]=x;v.x[1]=y;v.x[2]=z;v.x[3]=r;
            v.fixed=min({x,y,z,r})<2?0:-1;
            // To be B, all 8 incoming slots must have a source.
            int inmask=0;
            for(int j=0;j<12;j++){
                auto &s=unique[j];int *d=s.d;
                int to=min({x+d[0],y+d[1],z+d[2],r+d[3]})>=2?id(x+d[0],y+d[1],z+d[2]):-1;
                int from=min({x-d[0],y-d[1],z-d[2],r-d[3]})>=0?id(x-d[0],y-d[1],z-d[2]):-1;
                adj[p].id[j]=11*to;adj[p].id[12+j]=11*from;
                if(from>=0)inmask|=1<<j;
            }
            if(v.fixed<0&&inmask!=4095){
                for(int a=3;a<11;a++){
                    bool ok=false;
                    for(int k=0;k<3;k++)ok|=adj[p].id[offset[a][k]]>=0;
                    if(!ok)v.fixed=0;
                }
            }
            auto &buf=seed[p];
            if(file.empty()){
                int ord[4]={0,1,2,3};
                for(int i=1;i<4;i++)for(int j=i;j>0&&v.x[ord[j]]<v.x[ord[j-1]];j--)swap(ord[j],ord[j-1]);
                int c=(y+2*z+3*r+phase)%11;
                int i=min(ord[0],ord[1]),j=max(ord[0],ord[1]);
                auto &s=patterns[i][j];
                int it=((min<int>(106,v.x[i])*107+min<int>(106,v.x[j]))*11+c)*3;
                for(int a=0;a<3;a++)buf[a]=s[it+a];
            }else{
                input>>buf[0];if(buf[0]!='.')input>>buf[1]>>buf[2];assert(input);
            }
            v.type=buf[0]=='.';
            if(v.fixed==0&&v.type){v.type=0;buf.fill('?');}
        }
        for(int u=0;u<M;u++)if(!V[u].type){
            for(int a=0;a<3;a++){
                int g=seed[u][a]-65;
                if(g<0||g>=24)continue;
                auto &m=step[g];assert(a==m.a);
                int j=0;while(slotEdge[a][j]!=g)j++;
                int p=11*u+a,b=neighbor(p,j);
                if(b>=0&&V[b/11].type&&mate[b]==OFF){mate[b]=p;mate[p]=b;}
            }
        }
        for(int u=0;u<M;u++)for(int b=0;b<11;b++){
            int p=11*u+b;
            if(mate[p]==OFF&&(b>=3)==V[u].type)addfree(p);
        }
        changes=candidates(*this,phi);
        cerr<<"N "<<N<<" sites "<<M<<" raw "<<count(0)<<" "<<count(1)<<" diff "<<diff()<<" triples "<<changes.size()<<" t "<<sec()<<"\n";
        assert((count(0)-count(1))%11==0);
    }
    int neighbor(int p,int j)const{
        int a=p%11;
        return adj[p/11].id[offset[a][j]]+target[a][j];
    }
    static int deg(int p){return p%11>=3?3:8;}
    void save(const string &name){
        ofstream f(name+".part");assert(f);
        for(int u=0;u<M;u++){
            if(V[u].type)f<<'.';
            else for(int i=0;i<3;i++){
                int b=mate[11*u+i];assert(b!=OFF);
                f<<(b<0?'?':char('A'+sg[i][b%11-3]));
            }
            if((u+1)%100==0) f<<'\n';
        }
        f<<'\n';f.close();assert(f);int rc=rename((name+".part").c_str(),name.c_str());assert(!rc);
    }
    void rolltag(){if(stamp>1900000000){fill(tag.begin(),tag.end(),0);stamp=0;}stamp++;}
    // Stop when reaching a large alternating component or another open slot.
    int reach(int p,int maxSteps,bool mutate){
        assert(freep(p));rolltag();
        que[0]=p;tag[p]=stamp;par[0]=-1;int tail=1;
        for(int i=0;i<tail&&i<maxSteps;i++){
            int a=que[i];
            for(int j=0;j<deg(a);j++){
                int b=neighbor(a,j);if(b<0)continue;
                int v=mate[b];
                if(v<OFF&&mutate){
                    while(i>=0){
                        a=que[i];int next=mate[a];set(a,b);set(b,a);
                        b=next;i=par[i];
                    }
                    return 0;
                }
                if(v>=0 && tag[v]!=stamp){tag[v]=stamp;par[tail]=i;que[tail++]=v;}
            }
        }
        if(mutate)rate(p,tail<=cap);
        return tail;
    }
    void refresh(int limit){
        commit();
        for(auto &s:hard)while(!s.empty())changeH(s.back(),false);
        for(int k=0;k<2;k++)for(int i=count(k)-1;i>=0;i--){
            reach(holes[k][i],limit,true);commit();
        }
    }
    void change(int u){
        auto &v=V[u];int k=v.type;
        assert(v.fixed==-1);
        v.type^=1;
        int pending[11],r=0;
        for(int p=11*u;p<11*u+11;p++){
            if(side(p)==k){
                int b=mate[p];
                if(b>=0){set(b,-2);pending[r++]=b;}
                set(p,OFF);
            }else{set(p,-2);pending[r++]=p;}
        }
        for(int j=0;j<r;j++)reach(pending[j],cap,true);
    }
    int pick(int k,int tabu,int bound,int given=-1){
        auto &s=hard[k].empty()||(!holes[k].empty()&&rnd(13)==0)?holes[k]:hard[k];
        if(s.empty())return -1;
        int p=given<0?s[rnd(s.size())]:given;
        int sz=reach(p,min(cap,bound),false),choose=-1,n=0;
        for(int i=0;i<min(sz,bound);i++){
            int a=que[i],u=a/11;
            if(u!=tabu&&V[u].fixed<0&&rnd(++n)==0)choose=u;
            for(int j=0;j<deg(a);j++){
                int b=neighbor(a,j);if(b<0)continue;u=b/11;
                if(mate[b]==OFF&&u!=tabu&&V[u].fixed<0&&rnd(++n)==0)choose=u;
            }
        }
        return choose;
    }
    int fresh(int k,int from){
        int n=0,u=-1;
        for(int i=from;i<int(logH.size());i++){
            auto [a,b]=logH[i];
            if(side(a)==k&&hardpos[a]>=0&&rnd(++n)==0)u=a;
        }
        return u;
    }
    double loss(double w){return hc()+w*abs(count(1)-count(0)+h(0)-h(1))/11.;}
    int switches=0,trials=0;
    void special(double temp,double weight){
        for(int it=0;it<10;it++){
            auto [z,a,b]=changes[rnd(changes.size())];
            if(V[z].type||!V[a].type||!V[b].type||V[z].fixed>=0)continue;
            double l=loss(weight);trials++;
            change(z);change(a);change(b);
            double de=loss(weight)-l;
            if(de>0 && rnd.uniform()>exp(-de/temp)){
                undo();V[z].type=0;V[a].type=V[b].type=1;
            }else{commit();switches++;}
            return;
        }
    }
    int tabu=-1;
    bool perturb(double temp,double w){
        int k=diff()>0;
        if(hc()&&(rnd(10)||!diff()))k=rnd(hc())>=h(0);
        int u=pick(k,tabu,rnd(2)?16:3);
        if(u<0)return false;
        double e0=loss(w);
        int moved[12],n=0;
        int maxn=1+rnd(2)+(rnd(3)?0:rnd(6));
        while(n<maxn&&u>=0){
            int from=logH.size();
            moved[n++]=u;change(u);
            if(n>=maxn||loss(w)<e0||(loss(w)==e0&&rnd(3)))break;
            k^=1;
            int p=fresh(k,from);
            u=pick(k,u,9,rnd(5)?p:-1);
            for(int j=0;j<n;j++)if(moved[j]==u)u=-1;
        }
        double de=loss(w)-e0;
        if(de>0&&rnd.uniform()>exp(-de/temp)){
            undo();for(int j=0;j<n;j++)V[moved[j]].type^=1;
            return false;
        }
        commit();tabu=moved[0];return true;
    }
    long long bids=0;
    // Breadth-first distances in the transpose of the residual graph.
    int distance_labels(int k,int &active,int &farthest){
        fill(tag.begin(),tag.end(),INF);stamp=0;
        vector<int> q;q.reserve(3*M);
        for(int p:holes[1-k]){tag[p]=0;q.push_back(p);}
        for(size_t t=0;t<q.size();t++){
            int b=q[t];int d=tag[b]+1;
            for(int i=0;i<deg(b);i++){
                int a=neighbor(b,i);if(a<0)continue;
                int c=mate[a];
                if(c>=0&&tag[c]==INF){tag[c]=d;q.push_back(c);}
            }
        }
        active=0;farthest=0;
        for(int a:holes[k]){
            int low=INF;
            for(int i=0;i<deg(a);i++){
                int b=neighbor(a,i);if(b>=0)low=min(low,tag[b]);
            }
            if(low<INF){active++;farthest=max(farthest,low);}
        }
        return int(q.size());
    }
    // Price raising on the bipartite matching, applied only to fixed types.
    void sweep(int k,int top,long long budget){
        long long end=bids+budget;
        for(int j=count(k)-1;j>=0&&count(1-k);j--){
            int root=holes[k][j],a=root;
            delfree(a);mate[a]=OFF;
            while(true){
                int low=INF,hi=INF,b=-1;
                bids++;
                for(int i=0;i<deg(a);i++){
                    int v=neighbor(a,i);
                    if(v<0||mate[v]==OFF)continue;
                    int l=tag[v];
                    if(l<low){hi=low;low=l;b=v;}else hi=min(hi,l);
                }
                if(low>=top||bids>=end){
                    addfree(a);
                    if(bids>=end)return;
                    break;
                }
                int old=mate[b];
                if(old<OFF)delfree(b);
                mate[a]=b;mate[b]=a;tag[b]=min(INF,hi+1);
                if(old<OFF)break;
                a=old;mate[a]=OFF;
            }
        }
    }
    bool global(int rounds=30){
        commit();
        for(auto &s:hard)while(!s.empty())changeH(s.back(),false);
        int k=count(0)>count(1);
        double t=sec();bids=0;int j=0;
        for(;count(0)&&count(1)&&j<rounds;j++){
            int active=-1,d=0,r=0;
            if(!j){
                fill(tag.begin(),tag.end(),1);
                for(int b:holes[1-k])tag[b]=0;
                sweep(k,9,2LL*M);
            }else{
                r=distance_labels(k,active,d);
                if(!active)break;
                sweep(k,max(12,d+6),6LL*M);
            }
            cerr<<"matching "<<j<<" reach "<<r<<" active "<<active<<" distance "<<d<<" bids "<<bids<<" free "<<count(0)<<" "<<count(1)<<" t "<<sec()-t<<"\n";
        }
        fill(tag.begin(),tag.end(),0);stamp=0;
        refresh(cap);
        cerr<<"matching finished free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<"\n";
        return j<rounds;
    }
    void run(string pre,double duration,double temp,double w,int startcap,int mode){
        cap=startcap;
        double start=sec(),next=0,ck=0,best=1e18;
        double nextglobal=start+160;
        long long it=0,accepted=0;
        if(mode==2||mode==3)global();
        else refresh(450);
        if(mode==3){save(pre+(total()?".best":".sol"));return;}
        for(;;){
            double now=sec();
            if(!total()){save(pre+".sol");cerr<<"SOLVED "<<sec()<<"\n";return;}
            if(!hc()&&!diff()&&total()&&cap<2000){
                if(total()<3000||cap>=100){global();nextglobal=sec()+100;}
                if(!total())continue;
                cap*=2;refresh(cap);
            }
            if(now>nextglobal&&hc()<300&&abs(diff())<100){
                global(6);nextglobal=sec()+190;
                if(!total())continue;
            }
            if(now>=next||now-start>=duration){
                cerr<<"t "<<now<<" iter "<<it<<" accept "<<accepted<<" raw "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" diff "<<diff()<<" cost "<<loss(w)<<" triple "<<switches<<"/"<<trials<<" cap "<<cap<<"\n";
                next=now+10;
            }
            if(now>=ck||now-start>=duration){
                if(loss(w)<=best){save(pre+".best");best=loss(w);}
                ck=now+45;
            }
            if(now-start>=duration){save(pre+".last");break;}
            int chunk=hc()>400?65536:hc()>60?32768:hc()>8?16384:4096;
            if(total()>5000)chunk=max(chunk,32768);
            for(int j=0;j<chunk&&total();j++,it++){
                if(diff()>0&&rnd(9)==0)special(temp,min(w,.77));
                else accepted+=perturb(temp,w);
            }
            if(hc()<100&&abs(diff())<30&&cap<60)cap=60;
            if(hc()<12&&abs(diff())<4&&cap<130)cap=130;
            refresh(max(cap,192));
        }
    }
};
#ifndef SPARSE_LIBRARY
int main(int argc,char**argv){
    if(argc<4){cerr<<"sparse N prefix cpu_seconds [seed temp w cap mode phase input]\n";return 2;}
    rnd.x=argc>4?atoll(argv[4]):313;
    Fast solver;solver.generate(atoi(argv[1]),argc>9?atoi(argv[9]):0,argc>10?argv[10]:"");
    solver.run(argv[2],atof(argv[3]),argc>5?atof(argv[5]):.2,argc>6?atof(argv[6]):1.6,argc>7?atoi(argv[7]):34,argc>8?atoi(argv[8]):1);
}
#endif
