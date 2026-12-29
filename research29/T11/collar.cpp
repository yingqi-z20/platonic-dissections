// Complete all remaining slots at the two outermost lattice depths.
// The 24 local labels of a site are counted as 3 x 8 or 8 x 3.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <string>
#include <fstream>
using namespace std;
using X=array<int,3>;
using P=array<int,4>;
int inner=21;
#ifndef TIP_WIDTH
#define TIP_WIDTH 108
#endif
constexpr int K=TIP_WIDTH,M=K*K*K;
int lo(X x){return min({x[0],x[1],x[2]});}
int hi(X x){return max({x[0],x[1],x[2]});}
int rad(X x){return x[0]+x[1]+x[2];}
int id(X x){return lo(x)>=0&&hi(x)<K?(x[0]*K+x[1])*K+x[2]:-1;}
X point(int x){return {x/(K*K),x/K%K,x%K};}
struct Move{P d;int a,b;};
Move L[24];
vector<P> G;
int ab[3][8];
string table[4][4];
int tag[3*M],assigned[8*M],prevslot[3*M],parent[3*M];
int queueA[3*M],stamp;
struct Corner{
    int h,v,m,offset;
    P axis;
    int physical[24];
    vector<signed char> fixed,type;
    vector<pair<X,int>> apex;
    X image(X x,int g){for(int i=0;i<3;i++)x[i]+=L[g].d[i+1];return x;}
    void read(int layer,int peak,int q){
        h=layer;v=peak;offset=(q+11-layer*peak)%11;
        int w;cin>>w>>m;assert(w==v&&27<=m&&m<=30);
        axis[0]=peak;int k=1;for(int i=0;i<4;i++)if(i!=v)axis[k++]=i;
        for(int g=0;g<24;g++){
            P p{};
            for(int i=0;i<4;i++)p[axis[i]]=G[g][i];
            int t=find(G.begin(),G.end(),p)-G.begin();assert(t<24);physical[g]=t;
            for(int i=0;i<4;i++)assert(L[g].d[i]==L[t].d[axis[i]]);
        }
        X x{};int g;
        while(cin>>x[0]&&x[0]>=0){
            cin>>x[1]>>x[2]>>g;assert(cin&&g>=0&&g<24&&id(x)>=0&&id(image(x,g))>=0);
            apex.emplace_back(x,g);
        }
        assert(cin);
    }
    bool core(X x){return rad(x)<=inner||int(x[0]<5)+int(x[1]<5)+int(x[2]<5)>=2;}
    bool tube(X x){return rad(x)>=m&&int(x[0]<5)+int(x[1]<5)+int(x[2]<5)>=2;}
    int longaxis(X x){return int(max_element(x.begin(),x.end())-x.begin());}
    bool exterior(X x,X y,int g){
        int a=-1;
        for(int i=0;i<3;i++)if(max(x[i],y[i])>=K){a=i;break;}
        if(a<0){
            if(tube(x))a=longaxis(x);
            else if(tube(y))a=longaxis(y);
            else return false;
        }
        int i=(a==0?1:0),j=(a==2?1:2);
        int c=offset;for(int t=0;t<3;t++)c+=(axis[t+1]-v)*x[t];c=(c%11+11)%11;
        int p=physical[g];
        int row=(min(x[i],106)*107+min(x[j],106))*11+c;
        return table[axis[i+1]][axis[j+1]][row*3+L[p].a]==char('A'+p);
    }
    void install(int x,int y,int g){
        for(int side=0;side<2;side++){
            int u=side?y:x;if(u<0)continue;
            int a=side?L[g].b:L[g].a;
            auto &f=fixed[u*11+a];
            assert(f<0||f==g);assert(type[u]<0||type[u]==side);
            f=g;type[u]=side;
        }
    }
    void setup(){
        type.assign(M,-1);fixed.assign(M*11,-1);
        for(auto [x,g]:apex)if(core(x)||core(image(x,g)))install(id(x),id(image(x,g)),g);
        for(int i=0;i<K+7;i++)for(int j=0;j<K+7;j++)for(int k=0;k<K+7;k++){
            X x={i,j,k};
            if(hi(x)<K-3&&int(i<12)+int(j<12)+int(k<12)<2)continue;
            int u=id(x);
            for(int g=0;g<24;g++){
                X y=image(x,g);
                if(lo(y)<0)continue;
                int z=id(y);
                if((u>=0||z>=0)&&exterior(x,y,g))install(u,z,g);
            }
        }
        for(int u=0;u<M;u++){
            X x=point(u);
            if(core(x)){
                assert(type[u]>=0);
                for(int s=0;s<11;s++)if(int(s>=3)==type[u])assert(fixed[11*u+s]>=0);
            }
        }
    }
    // A positions at minimum depth 0 or 1; opposite positions all have minimum >=2.
    bool augment(int p){
        ++stamp;int n=1;queueA[0]=p;parent[p]=-1;tag[p]=stamp;
        for(int k=0;k<n;k++){
            int a=queueA[k];X x=point(a/3);
            for(int j=0;j<8;j++){
                int g=ab[a%3][j];X y=image(x,g);int v=id(y);
                if(v<0||lo(y)<2||type[v]==0||fixed[11*v+j+3]>=0)continue;
                int b=8*v+j,t=assigned[b];
                if(t<0){
                    while(a>=0){
                        assigned[b]=a;b=prevslot[a];a=parent[a];
                    }
                    return true;
                }
                if(tag[t]!=stamp){
                    tag[t]=stamp;parent[t]=a;prevslot[t]=b;queueA[n++]=t;
                }
            }
        }
        return false;
    }
    // Store every internal dart, including fixed ones, in physical coordinates.
    void emit(string fn){
        if(fn.empty())return;
        ofstream out(fn);assert(out);
        for(int u=0;u<M;u++){
            if(type[u]!=0){out<<'.';continue;}
            for(int a=0;a<3;a++){
                int g=fixed[u*11+a];
                out<<(g<0||id(image(point(u),g))<0?'?':char(65+physical[g]));
            }
        }
        out<<'\n';out.close();assert(out);
    }
    void run(string fn){
        setup();
        fill(assigned,assigned+8*M,-1);
        int found=0,fail=0;
        for(int u=0;u<M;u++){
            X x=point(u);
            if(lo(x)>1)continue;
            assert(type[u]!=1);
            for(int a=0;a<3;a++)if(fixed[11*u+a]<0){
                if(augment(3*u+a))found++;
                else if(++fail<=5)cerr<<"miss "<<h<<" "<<v<<" "<<x[0]<<" "<<x[1]<<" "<<x[2]<<" "<<a<<"\n";
            }
        }
        int count=0;

        for(int b=0;b<8*M;b++)if(assigned[b]>=0){
            int p=assigned[b];int g=ab[p%3][b%8];
            X x=point(p/3),y=image(x,g);assert(lo(x)<2&&lo(y)>=2&&id(y)==b/8);
            assert(fixed[p/3*11+p%3]<0&&fixed[b/8*11+b%8+3]<0);
            install(p/3,b/8,g);count++;

        }
        assert(count==found && fail==0);
        emit(fn);
        int gap=0,blank=0,partial=0;
        for(int u=0;u<M;u++){
            X x=point(u);int n=0;
            for(int a=0;a<11;a++)if(fixed[u*11+a]>=0){
                int g=fixed[u*11+a];assert((a<3?L[g].a:L[g].b)==a);
                assert(type[u]==int(a>=3));n+=a<3?8:3;
            }
            assert(n<=24);
            if(!fail&&lo(x)<2)assert(n==24);
            gap+=24-n;blank+=n==0;partial+=0<n&&n<24;
        }
        cout<<"layer "<<h<<" vertex "<<v<<" radius "<<m<<" new "<<count<<" fail "<<fail<<" uncovered "<<gap<<" blank "<<blank<<" partial "<<partial<<"\n"<<flush;
    }
};
#ifndef COLLAR_LIBRARY
int main(int argc,char**argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);if(argc>2)inner=stoi(argv[2]);
    P p{0,1,2,3};
    do{G.push_back(p);}while(next_permutation(p.begin(),p.end()));
    for(int g=0;g<24;g++){
        auto &s=L[g];for(int&n:s.d)cin>>n;cin>>s.a>>s.b;
        P v{-7,2,2,3};for(int i=0;i<4;i++)assert(s.d[i]==v[G[g][i]]);
        int k=1;while(G[g][k]!=(G[g][0]^2))k++;
        int c=0;for(int i=0;i<4;i++)for(int j=0;j<i;j++)c^=G[g][j]>G[g][i];
        int b=(find(G[g].begin(),G[g].end(),1)-G[g].begin())*2+c;
        assert(s.a==k-1&&s.b==3+b);ab[s.a][b]=g;
    }
    for(int layer=1;layer<=3;layer++){
        int h,q;cin>>h>>q;assert(h==layer&&q==(h==3?7:1));
        Corner A[4];for(int j=0;j<4;j++)A[j].read(h,j,q);
        for(int i=0;i<4;i++)for(int j=i+1;j<4;j++){
            int a,b;cin>>a>>b;assert(i==a&&b==j);string &s=table[i][j];s.clear();
            for(int k=0;k<107;k++){string r;cin>>r;assert(r.size()==107*11*3);s+=r;}
        }
        for(auto &a:A)a.run(argc>1?string(argv[1])+to_string(h)+to_string(a.v):"");
    }
}
#endif
