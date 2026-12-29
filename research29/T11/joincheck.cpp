// Verify the 24 physical labels directly. A cube file lists only internal darts.
// All crossing darts are enumerated afresh from the exterior tables.
#include <algorithm>
#include <array>
#include <cassert>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error "enable assertions"
#endif
using P=array<int,4>;
vector<P> perms;
#ifndef TIP_WIDTH
#define TIP_WIDTH 108
#endif
constexpr int K=TIP_WIDTH, M=K*K*K;
unsigned mu[24],nu[24],mask[M];
unsigned char kinds[M],state[M];
string T[4][4];
P delta[24];
int id(P x,int v){
    int u=0;
    for(int i=0;i<4;i++)if(i!=v){
        if(x[i]<0||x[i]>=K)return -1;
        u=K*u+x[i];
    }
    return u;
}
void add(int u,unsigned bits){
    if(u<0)return;
    assert(!(mask[u]&bits));
    mask[u]|=bits;
    kinds[u]|=__builtin_popcount(bits)==8?1:2;
}
int parity(P g){
    int r=0;
    for(int i=0;i<4;i++)for(int j=i+1;j<4;j++)r^=g[i]>g[j];
    return r;
}
int main(int argc,char**argv){
#ifdef TIP_MEASURE
    assert(argc==4);
    int requested=stoi(argv[2]);
    assert(requested>=10&&requested<=33&&requested%10<=3);
#endif
    assert(2<=argc&&argc<=4);
    bool complete=argc==4&&string(argv[3])=="completeA";
    int width=argc==4&&!complete?stoi(argv[3]):2;
    assert(2<=width&&width<=K);
    int radius=argc>=3?stoi(argv[2]):21;
    ios::sync_with_stdio(false);cin.tie(nullptr);
    P t{0,1,2,3},d{-7,2,2,3};
    do{perms.push_back(t);}while(next_permutation(t.begin(),t.end()));
    for(int g=0;g<24;g++){
        for(int i=0;i<4;i++){int h;cin>>h;assert(h==d[perms[g][i]]);delta[g][i]=h;}
        int a,b;cin>>a>>b;
        for(P r:perms){
            P p{};for(int i=0;i<4;i++)p[i]=r[perms[g][i]];
            int k=lower_bound(perms.begin(),perms.end(),p)-perms.begin();
            if((r[0]^r[2])==2)mu[g]|=1u<<k;
            if(r[1]==1&&!parity(r))nu[g]|=1u<<k;
        }
        assert(__builtin_popcount(mu[g])==8&&__builtin_popcount(nu[g])==3);
    }
    long long total=0;
    for(int ell=1;ell<=3;ell++){
        int l,q;cin>>l>>q;assert(l==ell&&q==(ell==3?7:1));
        for(int v=0;v<4;v++){
            int a,b,w;cin>>a>>b;assert(a==v);
            while(cin>>w&&w>=0)cin>>a>>a>>a;
            assert(cin);
        }
        for(int i=0;i<4;i++)for(int j=i+1;j<4;j++){
            int s,r;cin>>s>>r;assert(s==i&&r==j);
            auto&f=T[i][j];f.clear();
            for(int k=0;k<107;k++){string piece;cin>>piece;assert(piece.size()==107*11*3);f+=piece;}
        }
        long long layer=0;
        for(int v=0;v<4;v++){
#ifdef TIP_MEASURE
            if(10*ell+v!=requested)continue;
#endif
            fill(mask,mask+M,0u);fill(kinds,kinds+M,0);
            int a[3],r=0;for(int t=0;t<4;t++)if(t!=v)a[r++]=t;
#ifdef TIP_MEASURE
            ifstream in(argv[1]);assert(in);
#else
            ifstream in(argv[1]+to_string(ell)+to_string(v));assert(in);
#endif
            int out=0,enter=0,internal=0;
            // Dummy peak has the right residue. Its actual value is fixed by N.
            for(int i=0;i<K+7;i++)for(int j=0;j<K+7;j++)for(int k=0;k<K+7;k++){
                P x{};x[a[0]]=i;x[a[1]]=j;x[a[2]]=k;x[v]=-ell-i-j-k;
                int u=id(x,v);
                if(u>=0){
                    char e;in>>e;assert(in);
                    state[u]=e=='.';
                    if(e!='.')for(int z=0;z<3;z++){
                        if(z)in>>e;
                        assert(in);if(e=='?')continue;
                        int g=e-'A';assert(g>=0&&g<24);
                        P y=x;for(int t=0;t<4;t++)y[t]+=delta[g][t];
                        int w=id(y,v);assert(w>=0);
                        add(u,mu[g]);add(w,nu[g]);internal++;
                    }
                }
                if(max({i,j,k})<K-3)continue;
                int c=((q+x[1]+2*x[2]+3*x[3])%11+11)%11;
                for(int g=0;g<24;g++){
                    P y=x;for(int t=0;t<4;t++)y[t]+=delta[g][t];
                    if(min({y[a[0]],y[a[1]],y[a[2]]})<0)continue;
                    int w=id(y,v);
                    if((u<0)==(w<0))continue;
                    int sel=-1;
                    for(int s=0;s<3;s++){
                        if(max(x[a[s]],y[a[s]])<K)continue;
                        int p=a[s==0?1:0],h=a[s==2?1:2];
                        int ix=((min(x[p],106)*107+min(x[h],106))*11+c)*3;
                        bool yes=false;
                        for(int t=0;t<3;t++)yes|=T[p][h][ix+t]==char('A'+g);
                        assert(sel<0||sel==yes);sel=yes;
                    }
                    assert(sel>=0);
                    if(sel){add(u,mu[g]);add(w,nu[g]);out+=u>=0;enter+=u<0;}
                }
            }
            char e;assert(!(in>>e));
            int gap=0,thin=K,rad=3*K,partial=0,B=0,freeA=0,freeB=0;
            for(int u=0;u<M;u++){
                int t=24-__builtin_popcount(mask[u]);
                if(complete||argc==4){
                    if(!state[u]){
                        assert(!(kinds[u]&2)&&t%8==0);
                        if(complete)assert(t==0);
                        freeA+=t/8;
                    }else {assert(!(kinds[u]&1)&&t%3==0);B++;freeB+=t/3;}
                }
                if(!t)continue;
#ifdef TIP_EXPORT
                if(state[u]){
                    int open=0;
                    for(int g=0;g<24;g++)if(!(mask[u]&nu[g])){
                        auto &z=perms[g];
                        int b=3+2*(find(z.begin(),z.end(),1)-z.begin())+parity(z);
                        open|=1<<b;
                    }
                    assert(3*__builtin_popcount(open)==t);
                    cout<<"holes "<<u<<" "<<open<<"\n";
                }
#endif
                gap+=t;partial+=t<24;
                int i=u/K/K,j=u/K%K,k=u%K;
                thin=min({thin,i,j,k});rad=min(rad,i+j+k);
#ifndef TIP_MEASURE
                assert(min({i,j,k})>=width && i+j+k>radius);
                assert((i<5)+(j<5)+(k<5)<2);
#endif
            }
            assert((3*M-out+enter)%11==0&&gap%11==0);
            if(argc==4&&!complete){
                assert(freeB-freeA==11*B-(3*M-out+enter));
                assert(gap==8*freeA+3*freeB);
                cout<<"vacant "<<freeA<<" "<<freeB<<" surplus "<<(freeB-freeA)/11<<" ";
            }
            if(complete){
                assert(gap%33==0&&B-(3*M-out+enter)/11==gap/33);
                cout<<"all A full B "<<B<<" surplus "<<gap/33<<" ";
            }
            cout<<"layer "<<ell<<" peak "<<v<<" internal "<<internal<<" cut "<<out<<"+"<<enter<<" targetB "<<(3*M-out+enter)/11<<" gap "<<gap<<" partial "<<partial<<" min "<<thin<<" minR "<<rad<<" verified\n"<<flush;
#ifdef TIP_MEASURE
            return 0;
#endif
            layer+=gap;
        }
        total+=layer*(ell==2?4:1);
        cout<<"layer "<<ell<<" uncovered "<<layer<<"\n";
    }
    cout<<"uncovered volume fraction "<<total<<" / (24 n^3)\n";
}
