#include "../single/headers/probe.hpp"
#include <queue>
#include <deque>
#include <ctime>
using namespace std;
using Pt=array<short,18>;
using LL=long long;
using Vec=array<LL,3>;
using Par=array<LL,6>;
constexpr int kind[9]={0,0,1,1,1,2,2,2,2};
constexpr int sizeSlot[9]={6,6,4,4,4,3,3,3,3};
constexpr int baseSlot[9]={0,6,12,16,20,24,27,30,33};
constexpr V norm4[4]={{1,1,1},{1,1,-1},{1,-1,1},{1,-1,-1}};
struct Key {
    Pt q;
    int id;
    bool operator==(const Key&k)const{return id==k.id&&q==k.q;}
};
struct Hash {
    size_t operator()(const Key&k)const{
        uint64_t h=k.id;
        for(int x:k.q)h=h*0x9e3779b97f4a7c15ULL+uint64_t(x);
        h=(h^(h>>32))*0xbf58476d1ce4e5b9ULL;
        h=(h^(h>>27))*0x94d049bb133111ebULL;
        return h^(h>>31);
    }
};
Pt plusD(Pt a,const Pt&b,int k=1){
   for(int j=0;j<18;j++){int x=a[j]+b[j]*k;assert(-4095<=x&&x<=4095);a[j]=x;}
   return a;
}
LL f(int j,const Vec&x){return x[0]+norm4[j][1]*x[1]+norm4[j][2]*x[2];}
int states[4][5],src[4][36],coset[3][48];
Pt offset[3][48]{};
void layout(){
    init();
    for(auto&r:coset)fill(r,r+48,-1);
    for(int r=0;r<4;r++){
        for(int&x:states[r])cin>>x;
        for(int j=0;j<9;j++)for(int b=0;b<sizeSlot[j];b++){
            int h;cin>>h;assert(cin);
            src[r][baseSlot[j]+b]=h;
            int i=kind[j];
            assert(coset[i][h]==-1);coset[i][h]=r;
            if(i)for(int t=0;t<3;t++){
                int s=G[h][t];
                offset[i][h][6*t+3*(i-1)+abs(s)-1]=s>0?1:-1;
            }
        }
    }
}
struct Site{
    int cols[36];
    int count=0,depth=0;
    bool have=false,waiting=false,priority=false;
};
struct Var{
    int sites[3];
    int val=-1,why=-1,time=-1;
};
struct Board{
    Par P;
    LL low[4],N2;
    deque<Var> cols;
    deque<Site> rows;
    vector<Key> rowpos,varpos;
    vector<int> vdepth; int pointer=0;
    vector<int> change;
    deque<int> bfs,forced;
    unordered_map<Key,int,Hash> idR,idC;
    int counter=0,work=0,peak=0,fail=-1;
    Board(Par p,int ratio):P(p){
        Vec v={p[0],p[1],p[2]},w={p[3],p[4],p[5]};
        LL gap=min(f(0,w)-f(0,v),2*f(2,w)-f(2,v));
        for(int j=0;j<4;j++)low[j]=max(f(j,v),f(j,w));
        low[2]=max(low[2],2*f(2,w));low[3]=max(low[3],f(3,v)+gap);
        N2=max(3*f(1,w),f(0,w)*ratio/100);
    }
    Vec at(const Pt&x,int h)const{
        Vec v{};
        for(int j=0;j<3;j++)for(int k=0;k<6;k++)v[abs(G[h][j])-1]+=LL(x[j*6+k])*P[k]*(G[h][j]>0?1:-1);
        return v;
    }
    int rule(const Key&k)const{
        auto y=at(k.q,k.id);
        int e=G[k.id][0];
        if(k.q==Pt{}&&e!=1)return -9;
        for(int j=0;j<4;j++){
            LL z=f(j,y);
            bool forward=norm4[j][abs(e)-1]*(e>0?1:-1)>0;
            if(forward?(z>0):(z<low[j]))return -1-j;
            if(forward?(z<=low[j]-N2):(z>=N2))return -5-j;
        }
        return 0;
    }
    int vertex(Key k,int depth){
        auto w=idR.try_emplace(k,int(rows.size()));
        if(w.second){
            rowpos.push_back(k);rows.emplace_back();
            rows.back().depth=depth;

        }
        return w.first->second;
    }
    int variable(const Key&k,int d){
        auto old=idC.find(k);
        if(old!=idC.end())return old->second;
        int code=rule(k);
        if(code)return code;
        int i=cols.size();idC.emplace(k,i);cols.emplace_back();
        Var&x=cols.back();
        for(int&y:x.sites)y=-1;
        vdepth.push_back(d);varpos.push_back(k);
        return i;
    }
    int openrow(int j,int t){
        Key k=varpos[j];int h=k.id;
        int u=vertex({plusD(k.q,offset[t][h],-1),coset[t][h]},vdepth[j]+1);
        cols[j].sites[t]=u;
        return u;
    }
    void mark(int j,int v,int p){
        Var&x=cols[j];assert(x.val<0);x.val=v;x.why=p;x.time=counter++;
        for(int a=0;a<3;a++){
            int t=x.sites[a];
            if(t<0&&v)t=openrow(j,a);
            if(t<0)continue;

            auto&row=rows[t];
            if(row.have&&!row.waiting){row.waiting=true;change.push_back(t);}
            if(!row.have&&v&&!row.priority){row.priority=true;forced.push_back(t);}
        }
    }
    void build(int p){
        Key k=rowpos[p];Site&r=rows[p];
        assert(!r.have);
        for(int j=0;j<9;j++)for(int n=0;n<sizeSlot[j];n++){
            int t=baseSlot[j]+n,h=src[k.id][t];
            int i=variable({plusD(k.q,offset[kind[j]][h]),h},r.depth);
            r.cols[t]=i;
            if(i>=0){
                int &u=cols[i].sites[kind[j]];
                assert(u==-1||u==p);u=p;
                if(varpos[i].q==Pt{}&&G[h][0]==1&&cols[i].val<0)mark(i,1,-1);
            }
        }
        r.have=true;work++;peak=max(peak,r.depth);
    }
    bool revise(int p){
        auto&r=rows[p];
        r.waiting=false;
        int may=0,must=0,num[9]{};
        for(int j=0;j<9;j++){
            int b=1<<j;
            for(int a=0;a<sizeSlot[j];a++){
                int i=r.cols[baseSlot[j]+a];
                if(i<0||cols[i].val==0)continue;
                may|=b;num[j]++;
                if(cols[i].val==1){
                    if(must&b)return false;
                    must|=b;
                }
            }
        }
        int some=0,every=511;
        for(int m:states[rowpos[p].id])if(!(m&~may)&&!(must&~m)){some|=m;every&=m;}
        if(!some)return false;
        for(int j=0;j<9;j++){
            int b=1<<j;
            bool ban=!(some&b)||(must&b),yes=(every&b)&&num[j]==1;
            if(!ban&&!yes)continue;
            for(int a=0;a<sizeSlot[j];a++){
                int i=r.cols[baseSlot[j]+a];
                if(i>=0&&cols[i].val<0)mark(i,!ban,p);
            }
        }
        return true;
    }
#include "trace.inc"
    bool run(int limit){
        for(int j=0;j<4;j++)bfs.push_back(vertex({{},j},0));
        while(true){
            int p=-1;
            if(!change.empty()){p=change.back();change.pop_back();}
            else {
                if(work>=limit)return true;
                while(!forced.empty()&&rows[forced.front()].have)forced.pop_front();
                while(!bfs.empty()&&rows[bfs.front()].have)bfs.pop_front();
                if(!forced.empty()){p=forced.front();forced.pop_front();}
                else if(!bfs.empty()){p=bfs.front();bfs.pop_front();}
                else{
                    while(pointer<int(cols.size())*3){
                        int t=pointer%3,j=pointer/3;pointer++;
                        if(cols[j].sites[t]>=0)continue;
                        p=openrow(j,t);
                        if(!rows[p].have)break;
                        p=-1;
                    }
                    if(p<0)return true;
                }
                build(p);
            }
            if(!revise(p)){fail=p;return false;}
        }
    }
};
int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    layout();
    int k,b,j,limit=atoi(argv[1]),r=atoi(argv[2]);
    while(cin>>k>>b>>j){
        Par p;
        for(LL&x:p)cin>>x;
        assert(cin);
        Board z(p,r);if(!r){cin>>z.N2;if(argc>4)for(auto&x:z.low)cin>>x;assert(cin);}
        bool ok=z.run(limit);
        if(!ok)z.explain(z.fail,z.counter);
        if(argc>3){
            cout<<k<<" "<<b<<" "<<j<<" "<<z.kept.size()<<" "<<z.work<<endl;
            for(int a:z.kept){
                Key l=z.rowpos[a];
                cout<<l.id;
                for(int q:l.q)cout<<" "<<q;
                cout<<"\n";
            }
            cout<<flush;
            continue;
        }
        cout<<k<<" "<<b<<" "<<j<<" "<<ok<<" "<<z.work<<" "<<z.peak<<" "<<z.rows.size()<<" "<<z.cols.size()<<" "<<z.counter<<" "<<z.kept.size()<<" "<<z.visited.size()<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
}
