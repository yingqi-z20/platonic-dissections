#include "base.hpp"
// Eliminate permutations by the aggregated integer-part coverage equations.
// The 24 fractional permutations are averaged; no symmetry of the piece is assumed.
using State=array<signed char,84>;
struct Search:Data{
    int raw[11],w[11],p[11],id0[11],req[11],avail[165];
    unsigned char from[56][24][165];
    int cost[11],mask[165],eff[11],cnt[11];
    long long nodes[12]={},done=0,total=0,limit,tests;
    void setup(int h){
        init(h,8);
        assert(nT==165&&nS<=84);
        for(int i=0;i<nW;i++)for(int g=0;g<24;g++)for(int j=0;j<nT;j++){
            int u=pre[i][j];from[i][g][j]=u<0?255:su[g][u];
        }
    }
    bool validate(int depth,State&s){
        int now=(1<<depth)-1;
        int yes=0,no=0;
        for(int i=0;i<nS;i++){yes+=s[i]==1;no+=s[i]==-1;}
        if(yes>15||no>nS-15)return false;
        bool again=true;
        while(again){
            again=false;
            for(int i=0;i<nT;i++){
                int m=mask[i]&now;
                if(!m)continue;
                int occ=0,other=0,last=-1;
                for(int b=m;b;b&=b-1){
                    int k=__builtin_ctz(b),u=from[w[k]][p[k]][i];
                    if(s[u]==1&&++occ==2)return false;
                    if(!s[u]){other++;last=u;}
                }
                if(occ&&other){
                    for(int b=m;b;b&=b-1){
                        int k=__builtin_ctz(b),u=from[w[k]][p[k]][i];
                        if(!s[u]){s[u]=-1;again=true;if(++no>nS-15)return false;}
                    }
                }else if(!occ&&m==mask[i]){
                    if(!other)return false;
                    if(other==1){s[last]=1;again=true;if(++yes>15)return false;}
                }
            }
            if(yes==15||no==nS-15){
                for(int j=0;j<nS;j++)if(!s[j]){again=true;s[j]=yes==15?-1:1;}
                yes=15;no=nS-15;
            }
        }
        return true;
    }
    bool recurse(int depth,State s){
        if(depth==11)return true;
        int lo=depth&&w[depth]==w[depth-1]?p[depth-1]+1:0;
        int hi=depth?24:1;
        for(int g=lo;g<hi;g++){
            if(++tests>limit)return true;
            p[depth]=g;nodes[depth]++;
            State t=s;
            if(validate(depth+1,t)&&recurse(depth+1,t))return true;
        }
        return false;
    }
    bool board(array<int,7>b){
        int q=0;
        for(int j=0;j<nW;j++)if(*max_element(W[j].begin(),W[j].end())==d)raw[q++]=j;
        for(int x:b)raw[q++]=x;
        sort(raw,raw+11);
        int base[165];
        for(int i=0;i<nT;i++){
            int m=0;for(int j=0;j<11;j++)if(pre[raw[j]][i]>=0)m|=1<<j;
            base[i]=m;assert(m);
        }
        int selected=0;
        for(int i=0;i<11;i++){
            int best=-1,rate=-1;
            for(int j=0;j<11;j++)if(!(selected>>j&1)){
                int r=0;
                for(int a:base)if(a>>j&1){
                    int z=__builtin_popcount(a&~selected);
                    if(z==1)r+=200;
                    else if(z==2)r+=4;
                    else r+=z==3;
                    if(a==(1<<j))r+=40;
                }
                if(r>rate){best=j;rate=r;}
            }
            w[i]=raw[best];selected|=1<<best;
        }
        for(int i=0;i<nT;i++){
            mask[i]=0;
            for(int j=0;j<11;j++)if(pre[w[j]][i]>=0)mask[i]|=1<<j;
        }
        tests=0;
        return recurse(0,State{});
    }
};
int main(int argc,char**argv){
    static Search t;
    ios::sync_with_stdio(false);cin.tie(nullptr);assert(argc==3);
    t.setup(stoi(argv[1]));t.limit=stoll(argv[2]);
    array<int,7>b;int n=0,budget=0,kept=0;
    while(cin>>b[0]){
        for(int i=1;i<7;i++){cin>>b[i];assert(cin);}
        if(t.board(b)){
            budget+=t.tests>t.limit;kept++;
            for(int i=0;i<7;i++)cout<<b[i]<<(i==6?'\n':' ');
        }
        if(++n%2000==0)cerr<<"step "<<n<<" kept "<<kept<<" budget "<<budget<<endl;
    }
    cerr<<"shift "<<t.d<<" test "<<n<<" kept "<<kept<<" budget "<<budget<<" nodes";
    for(auto k:t.nodes)cerr<<" "<<k;cerr<<endl;
}
