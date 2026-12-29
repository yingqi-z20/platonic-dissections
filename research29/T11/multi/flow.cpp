// Exact integral multiplicity flows. Each point assigns m-t to its A slots,
// t to its B slots. The adjustment step changes t by just one.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <ctime>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
using X=array<int,4>;
struct Rng{
    uint64_t state;
    uint64_t u(){state^=state<<13;state^=state>>7;state^=state<<17;return state;}
    int operator()(int n){return (uint32_t(u())*uint64_t(n))>>32;}
    double uniform(){return (u()>>11)*0x1p-53;}
} pick{3251};
struct Holes{
    vector<int> site,pos;
    int total=0;
    void resize(int n){pos.assign(n,-1);}
    void add(int p){
        assert(pos[p]<0);pos[p]=site.size();site.push_back(p);
    }
    void del(int p){
        int i=pos[p];assert(i>=0);
        int b=site.back();pos[b]=i;site[i]=b;site.pop_back();pos[p]=-1;
    }
    int sample()const{return site[pick(site.size())];}
};
struct Flow{
    int N,S,Z,m,C,n;
    vector<X> Xs;
    vector<int> can,t;
    struct Edge{int a,b,g,v,ceiling;};
    struct Inc{int n=0;int list[8];void add(int i){assert(n<8);list[n++]=i;}};
    vector<Edge> E;
    vector<Inc> inc;
    vector<int> need,stamp,from,to,queue;
    Holes hole[2];
    int tm=0;
    static int k(int p){return p%11>=3;}
    static int c3(int n){return n*(n-1)*(n-2)/6;}
    int id(X x)const{
        int a=x[0],b=x[1],c=x[2];
        return n-c3(N-a+3)+b*(2*(N-a)+3-b)/2+c;
    }
    vector<pair<int,int>> history;
    void change(int p,int v,bool record){
        if(record)history.emplace_back(p,need[p]);
        auto &h=hole[k(p)];
        if(!need[p]&&v)h.add(p);
        if(!v&&need[p])h.del(p);
        h.total+=v-need[p];need[p]=v;assert(v>=0);
    }
    void weight(int e,int v,bool record){
        if(record)history.emplace_back(~e,E[e].v);
        E[e].v=v;assert(0<=v&&v<=E[e].ceiling);
    }
    void adjust(int u,int side){
        assert(can[u]);int b=u*11;
        history.emplace_back(11*n+u,t[u]);
        t[u]+=side?-1:1;assert(t[u]>=0&&t[u]<=m);
        for(int a=b;a<b+11;a++){
            if(k(a)!=side){change(a,need[a]+1,true);continue;}
            if(need[a]){change(a,need[a]-1,true);continue;}
            int j=-1,num=0;auto &d=inc[a];
            for(int i=0;i<d.n;i++){
                int e=d.list[i];if(E[e].v&&!pick(++num))j=e;
            }
            assert(j>=0);auto &f=E[j];
            weight(j,f.v-1,true);
            int q=f.a+f.b-a;change(q,need[q]+1,true);
        }
    }
    void undo(){
        for(auto it=history.rbegin();it!=history.rend();it++){
            auto [p,v]=*it;
            if(p<0)E[~p].v=v;else if(p>=11*n)t[p-11*n]=v;else change(p,v,false);
        }
        history.clear();
    }
    void init(string profile,double noise){
        n=c3(N+3);assert(n%11==0);int M=n*11;
        can.resize(n);t.resize(n);inc.resize(M);need.resize(M);stamp.resize(M);
        queue.resize(M);from.resize(M);to.resize(M);
        for(auto &h:hole)h.resize(M);
        ifstream input(profile);
        X x={};double w;
        map<X,double> prob;
        while(input>>x[0]>>x[1]>>x[2]>>x[3]>>w)prob[x]=w;
        vector<pair<double,int>> rest;
        int target=3*(n/11)*m;
        for(int a=0;a<=N;a++)for(int b=0;b<=N-a;b++)for(int c=0;c<=N-a-b;c++){
            int u=Xs.size();
            X z={a,b,c,N-a-b-c};Xs.push_back(z);assert(u==id(z));
            sort(z.begin(),z.end());
            if(z[0]<S||z[2]<Z)continue;
            can[u]=1;
            double f=prob.size()?prob.at(z):3./11;
            double v=min((double)m,max(0.,f*m+noise*(pick.uniform()-.5)));
            t[u]=int(v);target-=t[u];
            rest.emplace_back(v-t[u]+1e-7*pick.uniform(),u);
        }
        sort(rest.rbegin(),rest.rend());
        while(target>0)for(auto [a,u]:rest)if(target>0&&t[u]<m)t[u]++,target--;
        while(target<0)for(auto it=rest.rbegin();it!=rest.rend()&&target<0;it++)
            if(t[it->second])t[it->second]--,target++;
        int j=0;
        X p{0,1,2,3},v{-2*S-Z,S,S,Z};
        do{
            int s=0;
            for(int a=0;a<4;a++)for(int b=0;b<a;b++)s^=p[b]>p[a];
            int A=find(p.begin(),p.end(),p[0]^2)-p.begin()-1;
            int B=3+2*(find(p.begin(),p.end(),1)-p.begin())+s;
            for(int u=0;u<n;u++){
                X y=Xs[u];for(int a=0;a<4;a++)y[a]+=v[p[a]];
                if(*min_element(y.begin(),y.end())<S||!can[id(y)])continue;
                int a=11*u+A,b=11*id(y)+B;
                inc[a].add(E.size());inc[b].add(E.size());
                E.push_back({a,b,j,0,C});
            }
            j++;
        }while(next_permutation(p.begin(),p.end()));
        for(int u=0;u<n;u++)for(int a=11*u;a<11*(u+1);a++)change(a,k(a)?t[u]:m-t[u],false);
        assert(hole[0].total==hole[1].total);
    }
    void link(const string &file){
        ifstream in(file);int a,b,c;in>>a>>b>>c;assert(a==N&&b==2&&c==1&&m==3&&C==2);
        vector<string> s(n);
        for(auto &r:s){in>>r;assert(r.size()==24);}
        for(auto &f:E)f.ceiling=1+(s[f.a/11][f.g]=='1');
    }
    bool more(int p,int l,bool fill,bool record,int dead=0){
        assert(need[p]);int tail=1;stamp[p]=++tm;queue[0]=p;
        if(!hole[1-k(p)].total&&fill)return false;
        for(int i=0;i<tail&&i<l;i++){
            int a=queue[i];auto &d=inc[a];
            for(int j=0;j<d.n;j++){
                int e=d.list[j];auto f=E[e];
                if(f.v==f.ceiling)continue;
                int b=f.a+f.b-a;
                if(need[b]&&fill){
                    int q=a,v=min({need[p],need[b],f.ceiling-f.v});
                    for(;q!=p;){
                        auto h=E[from[q]],r=E[to[q]];v=min({v,h.v,r.ceiling-r.v});
                        q=h.a+h.b-q;q=r.a+r.b-q;
                    }
                    q=a;
                    change(p,need[p]-v,record);change(b,need[b]-v,record);weight(e,f.v+v,record);
                    for(;q!=p;){
                        int i=from[q],l=to[q];auto h=E[i],r=E[l];
                        weight(i,h.v-v,record);weight(l,r.v+v,record);
                        q=h.a+h.b-q;q=r.a+r.b-q;
                    }
                    return true;
                }
                auto &r=inc[b];
                for(int h=0;h<r.n;h++){
                    int g=r.list[h];auto z=E[g];if(!z.v)continue;
                    int c=z.a+z.b-b;
                    if(stamp[c]==tm||(dead&&stamp[c]==dead))continue;
                    queue[tail++]=c;stamp[c]=tm;from[c]=g;to[c]=e;
                }
            }
        }
        if(tail<=l&&dead)for(int i=0;i<tail;i++)stamp[queue[i]]=dead;
        avail=tail;
        return false;
    }
    int avail;
    void fix(int limit,bool record){
        int kind=hole[0].site.size()>hole[1].site.size(),dead=++tm;
        auto&r=hole[kind].site;
        for(int i=int(r.size())-1;i>=0&&hole[1-kind].total;i--){
            int p=r[i];while(need[p]&&more(p,limit,true,record,dead)){}
        }
    }
    int select(int k,int avoid,int l){
        int p=hole[k].sample();more(p,l,false,false);
        int u=-1,c=0;
        auto put=[&](int a){if(can[a]&&a!=avoid&&t[a]!=(k?0:m)&&!pick(++c))u=a;};
        for(int i=0;i<min(l,avail);i++){
            int a=queue[i];put(a/11);auto&d=inc[a];
            for(int j=0;j<d.n;j++){
                auto f=E[d.list[j]];if(f.v<f.ceiling)put((f.a+f.b-a)/11);
            }
        }
        return u;
    }
    void save(const string&name){
        ofstream f(name);assert(f);f<<N<<" "<<S<<" "<<Z<<" "<<m<<" "<<C<<"\n";
        for(int v:t)f<<v<<" ";
        f<<"\n";
        for(auto h:E)if(h.v)f<<h.a/11<<" "<<h.g<<" "<<h.v<<"\n";
    }
    void run(const string&path,double time,double heat,int limit){
        for(int l:{1,6,40,300,2500,11*n})fix(l,false);
        int best=hole[0].total;
        cerr<<"flow "<<N<<" m "<<m<<" C "<<C<<" initial missing "<<best<<endl;
        double start=double(clock())/CLOCKS_PER_SEC;
        long long it=0;double next=0;
        while(hole[0].total){
            if(it%256==0){
                double now=double(clock())/CLOCKS_PER_SEC-start;
                if(now>next||now>=time){
                    cerr<<"sec "<<now<<" step "<<it<<" current "<<hole[0].total<<" best "<<best<<endl;next=now+10;
                }
                if(now>=time)break;
            }
            int k=pick(2);it++;
            int a=select(k,-1,pick(3)?4:21);if(a<0)continue;
            int old=hole[k].total;
            adjust(a,k);int b=select(1-k,a,pick(3)?4:21);
            if(b<0){undo();continue;}
            adjust(b,1-k);fix(limit,true);
            int d=hole[k].total-old;
            if(d>0&&pick.uniform()>exp(-d/heat)){undo();continue;}
            history.clear();
            if(hole[k].total<best)best=hole[k].total;
            if(it%1024==0)fix(11*n,false);
        }
        if(!hole[0].total){
            assert(!hole[1].total);
            save(path);cerr<<"solved "<<it<<endl;
        }
    }
};
#ifndef FLOW_LIB
int main(int argc,char**argv){
    assert(argc>=9);Flow t;t.N=stoi(argv[1]);t.S=2;t.Z=3;t.m=stoi(argv[2]);t.C=stoi(argv[3]);
    pick.state=argc>9?stoull(argv[9]):335;
    t.init(argv[4],argc>10?stod(argv[10]):.09);
    t.run(argv[5],stod(argv[6]),stod(argv[7]),stoi(argv[8]));
}

#endif
