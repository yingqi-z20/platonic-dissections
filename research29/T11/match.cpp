// Heuristic assignment and augmenting-path repair on the T11 matching graphs.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
constexpr int OFF=-2,FREE=-1;
struct Random {
    uint64_t x;
    inline uint64_t roll(){ x^=x<<13;x^=x>>7;x^=x<<17;return x; }
    int operator()(int n) {return uint32_t(roll())*uint64_t(n)>>32;}
    double uniform(){return double(roll()>>11)*0x1p-53;}
} rnd{17};
struct Site {
    int x[4],fixed,type,mask;
};
struct Slot{
    int n=0,dst[8];
    void add(int p){assert(n<8);dst[n++]=p;}
};
struct Set {
    vector<int> a,idx;
    void init(int n){idx.assign(n,-1);}
    int size()const{return int(a.size());}
    void ins(int p){assert(idx[p]==-1);idx[p]=a.size();a.push_back(p);}
    void del(int p){int i=idx[p];assert(i>=0);idx[a.back()]=i;a[i]=a.back();a.pop_back();idx[p]=-1;}
    int sample(){return a[rnd(a.size())];}
};
struct Graph {
    vector<Site> V;
    vector<Slot> adj;
    vector<int> mate,seen,parent,q;
    Set holes[2];
    int G[3][8], nr=0;
    string prefix;
    inline static int side(int p){return p%11>=3;}
    int count(int k){return holes[k].size();}
    int score(){return count(0)+count(1);}
    void read(const string &file,const string &start=""){
        ifstream in(file);
        int A[24],B[24];for(int i=0;i<24;i++){in>>A[i]>>B[i];G[A[i]][B[i]-3]=i;}
        vector<array<int,24>> dest;
        Site v;
        while(in>>v.x[0]>>v.x[1]>>v.x[2]>>v.x[3]>>v.fixed>>v.type>>v.mask){
            array<int,24> y;
            for(int &z:y)in>>z;
            V.push_back(v);dest.push_back(y);
        }
        int n=V.size()*11;
        adj.resize(n);mate.assign(n,OFF);seen.assign(n,0);parent.resize(n);q.resize(n);
        for(int i=0;i<(int)V.size();i++)for(int j=0;j<24;j++)if(dest[i][j]>=0){
            int a=i*11+A[j],b=dest[i][j]*11+B[j];
            if(((V[i].mask>>(a%11))&1)||((V[b/11].mask>>(b%11))&1))continue;
            adj[a].add(b);adj[b].add(a);
        }
        initialize(start);
    }
    void initialize(const string &start){
        int n=V.size()*11;
        vector<int> order(V.size());iota(order.begin(),order.end(),0);
        for(int k=0;k<2;k++)holes[k].init(n);
        if(start!=""){
            ifstream f(start);char ch;
            for(auto &v:V){
                f>>ch;v.type=ch=='.';
                if(!v.type)f>>ch>>ch;
            }
            assert(f);
        }
        for(int u:order){
            Site &v=V[u];
            for(int k=0;k<11;k++)if(!adj[u*11+k].n && !(v.mask>>k&1)){
                int forced=k<3;
                assert(v.fixed<0||v.fixed==forced);v.fixed=forced;
            }
        }
        for(int u:order){
            Site &v=V[u];
            if(v.fixed>=0)v.type=v.fixed;
            for(int k=0;k<11;k++)if(!(v.mask>>k&1)&&(k>=3)==v.type){
                int p=11*u+k;mate[p]=FREE;holes[v.type].ins(p);
            }
        }
        int diff=count(0)-count(1);
        cerr<<"sites="<<V.size()<<" free-ratio="<<count_if(V.begin(),V.end(),[](Site v){return v.fixed<0;})<<" balance="<<diff<<" ";
        assert(diff%11==0);
#ifdef PREFILL
        if(start.size()){
            ifstream f(start);char ch;
            for(int i=0;i<(int)V.size();i++){
                f>>ch;if(ch=='.')continue;
                for(int a=0;a<3;a++){
                    if(a)f>>ch;
                    int p=i*11+a;
                    if(mate[p]!=FREE||ch<'A'||ch>'X')continue;
                    for(int j=0;j<adj[p].n;j++){
                        int b=adj[p].dst[j];if(mate[b]!=FREE||G[a][b%11-3]+65!=ch)continue;
                        mate[p]=b;mate[b]=p;holes[0].del(p);holes[1].del(b);break;
                    }
                }
            }
            assert(f);
        }
#endif
        repair(V.size()>150000?512:100000000);
        cerr<<"initial "<<count(0)<<" "<<count(1)<<"\n";
    }
    void save(const string &name){
        ofstream f(name);
        for(int u=0;u<(int)V.size();u++){
            if(V[u].type)f<<'.';
            else for(int i=0;i<3;i++){
                int b=mate[11*u+i];
                f<<(b==FREE?'?':b==OFF?'-':char('A'+G[i][b%11-3]));
            }
            if((u+1)%100==0) f<<'\n';
        }
        f<<'\n';
    }
    // Breadth first search on alternating paths, from either side.
    int mark=-1;
    bool aug(int p,int lim){
        assert(mate[p]==FREE);
        int side0=side(p);
        if(!count(1-side0))return false;
        q[0]=p;seen[p]=++nr;parent[p]=-1;
        int tail=1;
        for(int i=0;i<tail && i<lim;i++){
            int a=q[i];auto &s=adj[a];
            for(int j=0;j<s.n;j++){
                int b=s.dst[j],v=mate[b];
                if(v==FREE){
                    holes[side0].del(p);holes[1-side0].del(b);
                    while(a>=0){
                        int next=mate[a];mate[a]=b;mate[b]=a;
                        b=next;a=parent[a];
                    }
                    return true;
                }
                if(v>=0 && seen[v]!=nr && seen[v]!=mark){
                    seen[v]=nr;parent[v]=a;q[tail++]=v;
                }
            }
        }
        if(tail<=lim && mark>=0)for(int i=0;i<tail;i++)seen[q[i]]=mark;
        return false;
    }
    void repair(int lim=100000000){
        for(int l=1;l<=lim;l=(l<64?min(l*8,lim):lim)){
            int k=count(0)>count(1);
            mark=++nr;
            for(int i=count(k)-1;i>=0 && count(k^1);--i)aug(holes[k].a[i],l);
            mark=-1;
            if(l==lim)break;
        }
    }
    void flip(int u,int lim){
        Site &v=V[u];assert(v.fixed==-1);
        int k=v.type;
        v.type^=1;
        int pending[11],r=0;
        for(int p=11*u;p<11*u+11;p++){
            if(side(p)==k){
                int b=mate[p];
                if(b==FREE)holes[k].del(p);
                else {assert(b>=0);mate[b]=FREE;holes[1-k].ins(b);pending[r++]=b;}
                mate[p]=OFF;
            }
            else {
                assert(mate[p]==OFF);
                mate[p]=FREE;holes[1-k].ins(p);pending[r++]=p;
            }
        }
        for(int j=0;j<r;j++)aug(pending[j],lim);
    }
    int target(int k,int bound=6,int bad=-1){
        auto &h=holes[k];
        if(h.size()==0)return -1;
        int p=h.sample();
        q[0]=p;seen[p]=++nr;int tail=1,n=0,target=-1;
        for(int i=0;i<tail&&i<bound;i++){
            int a=q[i],u=a/11;
            auto &s=adj[a];
            if(u!=bad&&V[u].fixed==-1&&rnd(++n)==0)target=u;
            for(int j=0;j<s.n;j++){
                int b=s.dst[j],v=mate[b];u=b/11;
                if(v==OFF){
                    if(u!=bad&&V[u].fixed==-1&&rnd(++n)==0)target=u;
                }else if(v>=0 && seen[v]!=nr){
                    seen[v]=nr;q[tail++]=v;
                }
            }
        }
        return target;
    }
    void run(double sec,int lim,double heat,int mode){
        double t0=double(clock())/CLOCKS_PER_SEC,next=0;
        int best=score(),hold=0;
        long long good=0,total=0;
        save(prefix+".best");
        while(score()){
            if(total%4096==0){
                repair();
                double t=double(clock())/CLOCKS_PER_SEC-t0;
                if(t>=next){
                    cerr<<"time "<<t<<" iter "<<total<<" accept "<<good<<" now "<<count(0)<<" "<<count(1)<<" best "<<best<<"\n";next=t+min(5.,max(0.2,sec/10));
                    if(t>=sec)break;
                }
            }
            if(score()<best){
                best=score();hold=1;
            }
            if(hold&&score()==best&&(total%100<3||best<20)){save(prefix+".best");hold=0;}
            total++;
            int k=(count(0)==count(1)?rnd(2):count(0)<count(1));
            int u=target(k,rnd(2)?5:40);
            if(u<0)continue;
            int start=score();
            flip(u,lim);
            int v=-1;
            if((mode==1&&count(1-k)-count(k)==11)){
                v=target(1-k,rnd(2)?5:40,u);
                if(v>=0)flip(v,lim);
            }
            int delta=score()-start;
            if(delta>0 && rnd.uniform()>exp(-delta/heat)){
                if(v>=0)flip(v,lim);
                flip(u,lim);
            }else good++;
        }
        if(score()==0){cerr<<"solved "<<total<<"\n";save(prefix+".sol");}
    }
};
#ifndef LIBRARY
int main(int argc,char **argv){
    if(argc<4){cerr<<"match input output-prefix seconds [seed=1 aug=250 heat=0.45 mode=1 resume]\n";return 2;}
    rnd.x=argc>4?atoll(argv[4]):1;
    Graph g;g.prefix=argv[2];g.read(argv[1],argc>8?argv[8]:"");
    g.run(atof(argv[3]),argc>5?atoi(argv[5]):250,argc>6?atof(argv[6]):0.45,argc>7?atoi(argv[7]):1);
}
#endif
