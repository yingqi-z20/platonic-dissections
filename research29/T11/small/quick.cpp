#include "base.hpp"
// Dynamic order and bit masks for the aggregate equations in layer 8 (d=2,3,4).
struct Quick:Data{
#ifdef WIDE
    using Bit=unsigned __int128;
    static constexpr int MAXS=84,BLOCKS=11;
    static int pop(Bit z){return __builtin_popcountll(z)+__builtin_popcountll(z>>64);}
    static int bit0(Bit z){return Word(z)?firstbit(z):64+firstbit(z>>64);}
#else
    using Bit=Word;
    static constexpr int MAXS=56,BLOCKS=7;
    static int pop(Bit z){return __builtin_popcountll(z);}
    static int bit0(Bit z){return firstbit(z);}
#endif
    struct State{Bit one=0,zero=0;
#ifdef CAPS
        Bit some=0,mid=0,high=0,cut=0;
#endif
    };
#ifdef REFINED
#include "refine.hpp"
#else
    void beginboard(){}
    void revert(int){}
    bool extend(int){return true;}
    int rankbonus(int){return 0;}
#endif
    using Pattern=array<unsigned char,165>;
    Pattern back[56][24];
    int group[11],n;
    unsigned active,site[165];
    Bit maps[24][BLOCKS][256],invmap[24][BLOCKS][256];
    Bit full;
    long long limit,tests,nodes[12]={};
    static constexpr unsigned ALL=(1u<<24)-1;
    void setup(int h){
        init(h,8);assert(nS<=MAXS);full=(Bit(1)<<nS)-1;
        for(int g=0;g<24;g++){
            for(int t=0;t<BLOCKS;t++)for(int z=1;z<256;z++){
                int l=__builtin_ctz(z)+8*t;
                maps[g][t][z]=maps[g][t][z&(z-1)]|(l<nS?Bit(1)<<to[g][l]:0);
                invmap[g][t][z]=invmap[g][t][z&(z-1)]|(l<nS?Bit(1)<<su[g][l]:0);
            }
            for(int i=0;i<nW;i++)for(int j=0;j<165;j++)back[i][g][j]=pre[i][j]<0?255:su[g][pre[i][j]];
        }
    }
    static Bit trans(const Bit a[BLOCKS][256],Bit z){
        return a[0][z&255]|a[1][z>>8&255]|a[2][z>>16&255]|a[3][z>>24&255]|a[4][z>>32&255]|a[5][z>>40&255]|a[6][z>>48&255]
#ifdef WIDE
            |a[7][z>>56&255]|a[8][z>>64&255]|a[9][z>>72&255]|a[10][z>>80&255]
#endif
            ;
    }
    int left[11],prev[11];
    int historyW[11],historyG[11];
    // Contributions in the chosen placements, in prototype indices.
    Bit hit[165],dup[165];
    bool validate(State&s){
        for(;;){
            Bit one=s.one,zero=s.zero;
            for(int t=0;t<165;t++){
                Bit a=hit[t]&~zero;
                Bit z=a&one;
                if(z){
                    if(z&(z-1)||dup[t]&z)return false;
                    zero|=a^z;
                }else if(!(site[t]&active)){
                    if(!a)return false;
                    if(!(a&(a-1))&&!(dup[t]&a))one|=a;
                }
            }
            if(zero&one)return false;
            int v=pop(one),u=pop(zero);
            if(v>15||u>nS-15)return false;
            if(v==15)zero=full^one;
            if(u==nS-15)one=full^zero;
            if(one==s.one&&zero==s.zero)return true;
            s.one=one;s.zero=zero;
        }
    }
#ifdef LAYERS
#include "layers.hpp"
#endif
#ifdef COVER
#include "cover.hpp"
#endif
    long long all=0,ranks=0;
    bool profile(){
        ++all;
        int minimum[4]={d,d,d,d};
        for(int k=0;k<11;k++)for(int j=0;j<4;j++){
            int i=perms[historyG[k]][j];
            minimum[j]=min(minimum[j],W[historyW[k]][i]);
        }
        if(*max_element(minimum,minimum+4))return false;
        // The first three row differences have rank <=2 at every z=exp(t).
        for(int z=1;z<=4;z++){
            int power[5]={1};for(int k=1;k<=d;k++)power[k]=power[k-1]*z;
            long long f[4][4]={};
            for(int k=0;k<11;k++)for(int j=0;j<4;j++){
                int i=perms[historyG[k]][j];
                f[i][j]+=power[W[historyW[k]][i]];
            }
            for(int i=0;i<3;i++)for(int j=0;j<4;j++)f[i][j]-=f[3][j];
            for(int a=0;a<4;a++){
                int b=(a+1)%4,c=(a+2)%4;
                if(f[0][a]*(f[1][b]*f[2][c]-f[1][c]*f[2][b])
                  +f[0][b]*(f[1][c]*f[2][a]-f[1][a]*f[2][c])
                  +f[0][c]*(f[1][a]*f[2][b]-f[1][b]*f[2][a]))return false;
            }
        }
        ++ranks;
#ifdef LAYERS
        return layerTest.run(*this);
#elif defined(COVER)
        return cv.run(*this);
#else
        return true;
#endif
    }
#ifdef LEADER
#include "symmetry.hpp"
#endif
#ifdef CAPS
#include "pos.hpp"
#endif
    bool search(int depth,State s){
        if(!validate(s))return false;
        if(depth==11)return profile();
        Bit extra[11]={},taken[11]={};
#ifdef CAPS
        Ban ban[11]={};
        if(!caps(s,ban,extra,taken))return false;
#else
        for(int t=0;t<165;t++){
            unsigned q=site[t]&active;
            if(!q)continue;
            if(hit[t]&s.one){
                for(unsigned z=q;z;z&=z-1){
                    int i=__builtin_ctz(z);taken[i]|=Bit(1)<<pre[group[i]][t];
                }
            }else if(!(q&(q-1))&&!(hit[t]&~s.zero)){
                int i=__builtin_ctz(q);
                if(left[i]==1)extra[i]|=Bit(1)<<pre[group[i]][t];
            }
        }
#endif
        int ii=-1,score=-100000;
        unsigned candidates=0;
        for(unsigned q=active;q;q&=q-1){
            int i=__builtin_ctz(q),g=prev[i]+1;
            unsigned can=0;
            if(pop(taken[i])>nS-15||pop(extra[i])>15)return false;
            for(;g<24;g++){
#ifdef CAPS
                if(!usable(s,ban[i],extra[i],taken[i],g))continue;
#else
                if(trans(maps[g],s.one)&taken[i])continue;
                if(trans(maps[g],s.zero)&extra[i])continue;
#endif
                can|=1u<<g;
            }
            int m=__builtin_popcount(can);
            if(m<left[i])return false;
            int points=100*(24-m)/left[i]+100*pop(extra[i])+3*pop(taken[i])+left[i]*5+rankbonus(i);
            if(points>score){score=points;ii=i;candidates=can;}
        }
        assert(ii>=0);
#ifdef LEADER
        if(!depth)lead.setfirst(*this,ii);
#endif
        int i=ii,w=group[i],was=prev[i],l=left[i]--;
        if(!left[i])active^=1<<i;
        if(depth==0)candidates=1;
        else for(int b=1;b<l;b++)candidates^=1u<<(31-__builtin_clz(candidates));
        for(unsigned q=candidates;q;q&=q-1){
            if(++tests>limit)return true;
            int g=__builtin_ctz(q);nodes[depth]++;
            prev[i]=g;historyW[depth]=w;historyG[depth]=g;
#ifdef LEADER
            if(!lead.canonical(*this,depth))continue;
#endif
            Bit already=0,again=0;
            State t{s.one|trans(invmap[g],extra[i]),s.zero|trans(invmap[g],taken[i])};
            if((t.one&t.zero)||pop(t.one)>15||pop(t.zero)>nS-15)continue;
            for(int a=0;a<nS;a++){
                int target=dst[w][to[g][a]];
                Bit bit=Bit(1)<<a;
                already|=hit[target]&bit;
                again|=dup[target]&bit;
                dup[target]|=hit[target]&bit;
                hit[target]|=bit;
            }
#ifdef EARLY
            bool prelim=validate(t);
            if(prelim){
#endif
            if(extend(depth)
#ifdef INTERVAL
               &&intervals(depth,t)
#endif
               &&search(depth+1,t))return true;
            revert(depth);
#ifdef EARLY
            }
#endif
            for(int a=0;a<nS;a++){
                int target=dst[w][to[g][a]];
                Bit bit=Bit(1)<<a;
                hit[target]^=(~already)&bit;
                dup[target]^=already&(~again)&bit;
            }
        }
        active|=1u<<i;left[i]=l;prev[i]=was;
        return false;
    }
    bool pass(array<int,7>ex){
        int cnt[56]={};
        for(int i=0;i<nW;i++)if(*max_element(W[i].begin(),W[i].end())==d)cnt[i]++;
        for(int i:ex)cnt[i]++;
        n=0;for(int i=0;i<nW;i++)if(cnt[i]){
            left[n]=cnt[i];group[n]=i;prev[n++]=-1;
        }
        active=(1u<<n)-1;tests=0;
        for(int t=0;t<nT;t++){
            site[t]=hit[t]=dup[t]=0;
            for(int j=0;j<n;j++)if(pre[group[j]][t]>=0)site[t]|=1u<<j;
        }
        beginboard();
#ifdef LEADER
        lead.prepare(*this);
#endif
        return search(0,State{});
    }
};
#ifndef QUICK_LIB
int main(int argc,char**argv){
    static Quick t;assert(argc==3);ios::sync_with_stdio(false);cin.tie(nullptr);
    t.setup(stoi(argv[1]));t.limit=stoll(argv[2]);
    array<int,7>b;int n=0,k=0,h=0;
    while(cin>>b[0]){
        for(int i=1;i<7;i++){cin>>b[i];assert(cin);}
        if(t.pass(b)){
            for(int i=0;i<7;i++)cout<<b[i]<<(i==6?'\n':' ');
            k++;h+=t.tests>t.limit;cout.flush();
        }
        ++n;
#ifdef PROGRESS
        if(n%5==0||t.tests>500000)cerr<<"row "<<n<<" nodes "<<t.tests<<" survivors "<<k<<" hits "<<h<<endl;
#endif
        if(n%1000==0)cerr<<"step "<<n<<" keep "<<k<<" budget "<<h<<endl;
    }
    cerr<<n<<" tested "<<k<<" kept "<<h<<" budget full "<<t.all<<" rank "<<t.ranks<<" nodes";
    for(auto v:t.nodes)cerr<<" "<<v;
    cerr<<endl;
}
#endif
