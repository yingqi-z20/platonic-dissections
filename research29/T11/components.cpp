// Test the integer cells used by one or more layer tables. This checks
// connectivity only; the actual coverage is the separate job of verify.cpp.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using P=array<int,4>;
int sizeOf(int n){return int(1LL*(n+1)*(n+2)*(n+3)/6);}
struct DSU{
    vector<int> pa;int cc=0;
    DSU(int n):pa(n,0){}
    int root(int x){int u=x;while(pa[u]>0)u=pa[u]-1;while(u!=x){int p=pa[x]-1;pa[x]=u+1;x=p;}return u;}
    void join(int a,int b){
        if(a<0||b<0||!pa[a]||!pa[b])return;
        a=root(a);b=root(b);if(a==b)return;
        if(pa[a]>pa[b])swap(a,b);
        pa[a]+=pa[b];pa[b]=a+1;cc--;
    }
    void put(int a){if(!pa[a]){cc++;pa[a]=-1;}}
};
struct Cells{
    int n,base[4]{};vector<P> g;DSU gph;
    Cells(int n):n(n),gph(sizeOf(n-1)+sizeOf(n-2)+sizeOf(n-3)){
        base[2]=sizeOf(n-1);base[3]=base[2]+sizeOf(n-2);
        P q={0,1,2,3};do{g.push_back(q);}while(next_permutation(q.begin(),q.end()));
    }
    int id(const P& x,int r)const{
        if(*min_element(x.begin(),x.end())<0)return -1;
        int m=n-r-x[0];
        return base[r]+sizeOf(n-r)-sizeOf(m)+x[1]*(2*m+3-x[1])/2+x[2];
    }
    template<class F>void each(int r,F f){
        int t=n-r;
        for(int i=0;i<=t;i++)for(int j=0;j<=t-i;j++)for(int k=0;k<=t-i-j;k++)
            f(P{i,j,k,t-i-j-k});
    }
    void read(int r,bool test){
        each(r,[&](P x){
            char ch;
            if(!(cin>>ch))throw runtime_error("missing cell");
            if(ch=='.')return;
            for(int a=0;a<3;a++){
                if(a)cin>>ch;
                if(ch=='?'&&test)continue;
                if(ch<'A'||ch>'X')throw runtime_error("invalid letter");
                auto &p=g[ch-65];P q;
                for(int i=0;i<4;i++)q[p[i]]=x[i];
                gph.put(id(q,r));
            }
        });
    }
    void links(){
        for(int r=1;r<=2;r++)each(r,[&](P x){
            int a=id(x,r);
            if(gph.pa[a])for(int i=0;i<4;i++)if(x[i]){
                P y=x;y[i]--;gph.join(a,id(y,r+1));
            }
            // Opposite cells incident with a common unit edge. It suffices
            // to enumerate the two missing coordinates i,j of that edge.
            if(r==1)for(int i=0;i<4;i++)if(x[i])for(int j=i+1;j<4;j++)if(x[j]){
                P y=x,z=x;y[i]--;z[j]--;
                gph.join(id(y,2),id(z,2));y[j]--;
                gph.join(a,id(y,3));
            }
        });
    }
    void points(){
        each(0,[&](P v){
            int a=-1;
            for(int s=1;s<15;s++){
                P x=v;int t=0;
                for(int j=0;j<4;j++)if(s>>j&1){x[j]--;t++;}
                int b=id(x,t);
                if(b>=0&&gph.pa[b]){if(a<0)a=b;else gph.join(a,b);}
            }
        });
    }
    void small(){
        int shown=0;
        for(int r=1;r<=3;r++)each(r,[&](P x){
            int a=id(x,r);
            if(gph.pa[a]&&-gph.pa[gph.root(a)]<50&&shown++<12)
                cout<<"small cell "<<r<<" "<<x[0]<<" "<<x[1]<<" "<<x[2]<<" "<<x[3]<<"\n";
        });
    }
};
int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    if(argc<2)return 2;
    int n=stoi(argv[1]);
    if(n<12||n>1000)return 2;
    bool test=argc>5&&string(argv[5])=="--partial";
    Cells c(n);
    for(int r=1;r<=3;r++)for(int j=0;j<(argc>=5?stoi(argv[1+r]):1);j++)c.read(r,test);
    char ch;if(cin>>ch)throw runtime_error("trailing input");
    cout<<"active "<<c.gph.cc<<flush;
    c.links();cout<<" edge components "<<c.gph.cc<<"\n"<<flush;
    if(c.gph.cc==1)return 0;
    c.small();c.points();cout<<"vertex components "<<c.gph.cc<<"\n";
    if(c.gph.cc!=1)c.small();
    return c.gph.cc==1?10:20;
}
