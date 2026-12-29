// Low-memory exact matching for a frozen T11 type table. Reuses partial arcs.
// B slots bid for A slots. The reverse BFS is also an optimality test.
#include <algorithm>
#include <array>
#include <cassert>
#include <climits>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
static double sec(){return double(clock())/CLOCKS_PER_SEC;}
static constexpr int INF=100000000;
using V=array<int,4>;
struct Fixed{
    int n,m;
    struct Step{V d;int a,b;};
    Step moves[24];int lookup[3][8]{};
    int dA[3][8]{},dB[8][3]{};
    vector<array<int16_t,4>> site;
    vector<int> ids,A,B,price,blist,unmatched,queue;
    vector<array<int,3>> adj;
    long long bids=0;int missA;
    static int tetra(int k){return int((1LL*k*(k+1)*(k+2))/6);}
    int rank(int x,int y,int z)const{return m-tetra(n+1-x)+y*(2*(n-x)+3-y)/2+z;}
    int translate(int u,int g,int delta)const{
        auto &x=site[u];auto &d=moves[g].d;
        int a=x[0]+delta*d[0],b=x[1]+delta*d[1],c=x[2]+delta*d[2];
        if(min({a,b,c,x[3]+delta*d[3]})<0)return -1;
        return rank(a,b,c);
    }
    Fixed(int N,const string& fn):n(N),m(tetra(n+1)),site(m),ids(m,-1),A(3*m,-1),price(3*m,0){
        V p={0,1,2,3},v={-7,2,2,3};int index=0;
        do{
            auto &s=moves[index];int parity=0;
            for(int k=0;k<4;k++){
                s.d[k]=v[p[k]];
                if(p[k]==(p[0]^2))s.a=k-1;
                if(p[k]==1)s.b=2*k;
                for(int j=0;j<k;j++)parity^=p[j]>p[k];
            }
            s.b+=parity;lookup[s.a][s.b]=index;
            dA[s.a][s.b]=index;dB[s.b][s.a]=index;index++;
        }while(next_permutation(p.begin(),p.end()));
        ifstream in(fn);assert(in);
        int t=0;
        vector<int8_t> labels(3*m,-1);
        for(int x=0;x<=n;x++)for(int y=0;y<=n-x;y++)for(int z=0;z<=n-x-y;z++,t++){
            auto &p=site[t];p[0]=x;p[1]=y;p[2]=z;p[3]=n-x-y-z;
            char c;in>>c;assert(in);
            if(c=='.'){
                ids[t]=8*int(blist.size());blist.push_back(t);continue;
            }
            for(int j=0;j<3;j++){
                if(j)in>>c;
                if(c=='?')continue;
                int g=c-65;assert(g>=0&&g<24&&moves[g].a==j);
                labels[3*t+j]=g;
            }
        }
        B.assign(blist.size()*8,-1);adj.resize(B.size());
        missA=0;
        for(int u=0;u<m;u++)if(ids[u]<0){
            for(int a=0;a<3;a++){
                int g=labels[3*u+a];
                if(g<0){missA++;continue;}
                int t=translate(u,g,1);
                assert(t>=0&&ids[t]>=0);
                int b=ids[t]+moves[g].b;
                assert(B[b]<0);A[3*u+a]=b;B[b]=3*u+a;
            }
        }else{
            for(int b=0;b<8;b++)for(int a=0;a<3;a++){
                int t=translate(u,dB[b][a],-1);
                adj[ids[u]+b][a]=(t>=0&&ids[t]<0)?3*t+a:-1;
            }
        }
        for(int b=0;b<int(B.size());b++)if(B[b]<0)unmatched.push_back(b);
        cerr<<"n "<<n<<" input free "<<missA<<" "<<unmatched.size()<<" t "<<sec()<<"\n";
    }
    bool labels(){
        fill(price.begin(),price.end(),INF);
        queue.clear();queue.reserve(3*m);
        for(int u=0;u<m;u++)if(ids[u]<0)for(int a=3*u;a<3*u+3;a++)if(A[a]<0){
            price[a]=0;queue.push_back(a);
        }
        for(int i=0;i<int(queue.size());i++){
            int a=queue[i];int d=price[a]+1;
            for(int j=0;j<8;j++){
                int u=translate(a/3,dA[a%3][j],1);
                if(u<0||ids[u]<0)continue;
                int b=ids[u]+j,c=B[b];
                if(c>=0&&price[c]==INF){price[c]=d;queue.push_back(c);}
            }
        }
        int live=0,far=0;
        for(int b:unmatched){
            int d=INF;
            for(int a:adj[b])if(a>=0)d=min(d,price[a]);
            if(d<INF){live++;far=max(far,d);}
        }
        cerr<<"reverse reach "<<queue.size()<<" live "<<live<<" maxdist "<<far<<" t "<<sec()<<"\n";
        return live!=0;
    }
    void sweep(long long maxBids,int depth){
        int k=1;
        long long end=bids+maxBids;
        while(!unmatched.empty()&&missA>0&&bids<end){
            int progressed=0;
            for(int j=0;j<int(unmatched.size());){
                int b=unmatched[j];
                for(int t=0;t<k;t++){
                    int a=-1,low=INF,hi=INF;
                    for(int c:adj[b])if(c>=0){
                        int d=price[c];
                        if(d<low){hi=low;low=d;a=c;}
                        else hi=min(hi,d);
                    }
                    if(low>=depth)break;
                    bids++;progressed++;
                    int old=A[a];
                    price[a]=min(INF,hi+1);
                    A[a]=b;B[b]=a;b=old;
                    if(old<0){missA--;break;}
                    B[b]=-1;
                }
                if(b<0){unmatched[j]=unmatched.back();unmatched.pop_back();}
                else unmatched[j++]=b;
            }
            if(!progressed)break;
            k=min(k*2,256);
        }
        cerr<<"bids "<<bids<<" free "<<missA<<" "<<unmatched.size()<<" t "<<sec()<<"\n";
    }
    void finish(){
        for(int a=0;a<int(A.size());a++)price[a]=int(A[a]>=0);
        sweep(2LL*m,10);
        int pass=0;
        while(missA&&unmatched.size()&&labels()){
            sweep((4LL+min(20,pass))*m,INF);
            pass++;
        }
        cerr<<"maximum, free A "<<missA<<" B "<<unmatched.size()<<" t "<<sec()<<"\n";
    }
    void write(string out){
        ofstream f(out);assert(f);
        for(int u=0;u<m;u++){
            if(ids[u]>=0)f<<'.';
            else for(int a=0;a<3;a++){
                int b=A[3*u+a];
                f<<(b<0?'?':char(65+lookup[a][b%8]));
            }
            if((u+1)%100==0)f<<'\n';
        }
        ofstream g(out+".holes");
        auto line=[&](int s,int p,int k){
            auto &x=site[p];
            g<<s<<" "<<k<<" "<<x[0]<<" "<<x[1]<<" "<<x[2]<<" "<<x[3]<<"\n";
        };
        for(int a=0;a<int(A.size());a++)if(ids[a/3]<0&&A[a]<0)line(0,a/3,a%3);
        for(int b:unmatched)line(1,blist[b/8],b%8);
    }
};
int main(int argc,char **argv){
    ios::sync_with_stdio(false);
    if(argc<4)return 2;
    Fixed f(stoi(argv[1]),argv[2]);f.finish();f.write(argv[3]);return 0;
}
