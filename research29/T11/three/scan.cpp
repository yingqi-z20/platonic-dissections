// Search for a three-shift configuration. Tests open vertex constraints only.
// In the corner centered at 0 the last three coordinates control feasibility.
// For a full layer all four coordinates are tested.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
using X=array<int,4>;
using Mask=unsigned;
const Mask ALL=(1<<24)-1;
const int BASE=64;
vector<X> perms;
int mul[24][24],invp[24];
int par[24];
Mask product(Mask h,int p){
    Mask t=0;for(;h;h&=h-1)t|=1<<mul[__builtin_ctz(h)][p];
    return t;
}
vector<Mask> sub(int n){
    set<Mask> r;
    for(int i=0;i<24;i++)for(int j=0;j<24;j++){
        Mask s=1,k;
        do{k=s;s|=product(k,i)|product(k,j);}while(s!=k);
        if(__builtin_popcount(s)==n)r.insert(s);
    }
    return vector<Mask>(r.begin(),r.end());
}
void init(){
    X p={0,1,2,3};
    do{perms.push_back(p);}while(next_permutation(p.begin(),p.end()));
    for(int a=0;a<24;a++){
        auto f=perms[a];
        for(int i=0;i<4;i++)for(int j=0;j<i;j++)par[a]^=f[i]<f[j];
        for(int b=0;b<24;b++){
            for(int j=0;j<4;j++)p[j]=f[perms[b][j]];
            int z=lower_bound(perms.begin(),perms.end(),p)-perms.begin();
            mul[a][b]=z;if(!z)invp[a]=b;
        }
    }
}
vector<Mask> cosets(Mask group){
    set<Mask> r;for(int j=0;j<24;j++)r.insert(product(group,j));
    return vector<Mask>(r.begin(),r.end());
}
vector<X> points(int n){
    vector<X> r;
    for(int a=0;a<=n;a++)for(int b=0;b<=n-a;b++)for(int c=0;c<=n-a-b;c++)r.push_back({n-a-b-c,a,b,c});
    return r;
}
int idx(X x){return x[1]*BASE*BASE+x[2]*BASE+x[3];}
using Off=array<X,3>;
using Shape=array<Mask,3>;
struct Solver{
    X dd[3][24];
    int dif[3][24],N,H;
    Mask lab[3][24];bool skip[24];
    Mask occ[BASE*BASE*BASE]{};
    struct Choice{int x,g;};
    struct List{
        int count;Choice out[11];
        void push(int x,int g){out[count++]={x,g};}
    } options[24];
    struct Site{X a;int u;};
    vector<Site> sites;
    vector<Choice> used;
    void prepare(Off t,Shape A){
        H=accumulate(t[0].begin(),t[0].end(),0);
        for(int g=0;g<24;g++){
            skip[g]=false;
            for(int j=0;j<3;j++){
                auto &d=dd[j][g];
                for(int k=0;k<4;k++)d[k]=t[j][perms[g][k]];
                dif[j][g]=idx(d);
                lab[j][g]=product(A[j],g);
                for(int i=0;i<j;i++)if(d==dd[i][g]&&(lab[j][g]&lab[i][g]))skip[g]=true;
            }
        }
        for(int i=0;i<24;i++){
            auto &q=options[i];q.count=0;
            for(int k=0;k<3;k++)for(int g=0;g<24;g++)if((lab[k][g]>>i&1)&&!skip[g])q.push(k,g);
        }
    }
    void add(Choice c){
        int u=c.x,g=c.g;
        for(int j=0;j<3;j++)occ[u+dif[j][g]]|=lab[j][g];
        used.push_back(c);
    }
    void undo(int s){
        while((int)used.size()>s){
            auto c=used.back();used.pop_back();
            for(int i=0;i<3;i++)occ[c.x+dif[i][c.g]]^=lab[i][c.g];
        }
    }
    void eligible(const Site& x,int i,List& out,int limit){
        auto &s=options[i];
        out.count=0;
        for(int j=0;j<s.count;j++){
            auto [k,g]=s.out[j];auto &d=dd[k][g];
            if(x.a[0]<d[0]||x.a[1]<d[1]||x.a[2]<d[2]||x.a[3]<d[3])continue;
            int u=x.u-dif[k][g];
            if((occ[u+dif[0][g]]&lab[0][g])||(occ[u+dif[1][g]]&lab[1][g])||(occ[u+dif[2][g]]&lab[2][g]))continue;
            out.push(u,g);
            if(out.count>=limit)return;
        }
    }
    int budget;
    // Results 0 contradiction, 1 satisfied, 2 inconclusive.
    int search(){
        if(--budget<0)return 2;
        List winner,cur;
        for(;;){
            size_t before=used.size();winner.count=12;
            for(auto&x:sites){
                Mask rest=ALL^occ[x.u];
                while(rest){
                    int i=__builtin_ctz(rest);
                    eligible(x,i,cur,winner.count);
                    if(!cur.count)return 0;
                    if(cur.count==1){
                        add(cur.out[0]);rest&=~occ[x.u];
                    }else{
                        if(cur.count<winner.count)winner=cur;
                        rest&=rest-1;
                    }
                }
            }
            if(before==used.size())break;
        }
        if(winner.count==12)return 1;
        int save=used.size();
        for(int j=0;j<winner.count;j++){
            add(winner.out[j]);int r=search();if(r)return r;
            undo(save);
        }
        return 0;
    }
    int trial(int m,int cap,int n=-1){
        N=n<0?m+H:n;
        assert(m+H<BASE);
        sites.clear();
        for(int a=0;a<=m;a++)for(int b=0;b<=a;b++)for(int c=0;c<=a-b;c++){
            X x={N-a,b,c,a-b-c};
            sites.push_back({x,idx(x)});
        }
        budget=cap;
        int r=search();undo(0);return r;
    }
};
Solver S;
void info(Off T,Shape A){
    for(auto&x:T)for(int j:x)cout<<j<<" ";
    for(unsigned j:A)cout<<j<<" ";
    cout<<"\n";
}
int main(int argc,char**argv){
    init();
    if(argc<3)return 1;
    int h=atoi(argv[1]),mode=atoi(argv[2]),cap=argc>3?atoi(argv[3]):50;
    vector<Mask> four=sub(4),three=sub(3);
    vector<Shape> conf;
    set<Mask> choices;
    // Input orientation normalized by common right multiplication.
    // The first block is a subgroup. Normalize C3 to fix 0 when possible.
    for(Mask a:four){
        bool trans=true;
        for(int i=0;i<4;i++){
            bool hit=false;for(int j=0;j<24;j++)if((a>>j&1)&&perms[j][0]==i)hit=true;
            if(!hit)trans=false;
        }
        bool klein=true;for(int i=0;i<24;i++)if((a>>i&1)&&par[i])klein=false;
        if(mode<2&&!trans)continue;
        if(mode==0&&!klein)continue;
        for(Mask b:four){
            if(mode<3&&b!=a)continue;
            for(Mask c:three){
                int p=0;
                while((c&((1u<<6)-1))!=c&&p<4){
                    bool ok=true;for(int j=0;j<24;j++)if((c>>j&1)&&perms[j][p]!=p)ok=false;
                    if(ok)break;
                    p++;
                }
                if(trans&&p)continue;
                for(Mask bb:cosets(b))for(Mask cc:cosets(c))conf.push_back({a,bb,cc});
            }
        }
    }
    cerr<<"orientations "<<conf.size()<<"\n";
    vector<int> ms={0,1,2,3,h,h+2,2*h};
    sort(ms.begin(),ms.end());ms.erase(unique(ms.begin(),ms.end()),ms.end());
    vector<long long> stats(ms.size()+1);
    vector<X> pts=points(h);
    X u={h,0,0,0};int cases=0;
    for(X t:pts)for(X w:pts){
        if(t==u||w==u||t==w||min(t[0],w[0])>0)continue;
        if(*max_element(t.begin(),t.end())==h&&*max_element(w.begin(),w.end())==h)continue;
        if(mode==4&&*max_element(t.begin(),t.end())!=h)continue;
        int k=h;for(int i:t)k=gcd(k,i);for(int i:w)k=gcd(k,i);
        if(k>1)continue;
        Off T={u,t,w};
        for(auto A:conf){
            S.prepare(T,A);
            stats[0]++;
            bool stop=false;
            int state=0;
            for(int j=0;j<(int)ms.size();j++){
                state=S.trial(ms[j],cap);
                if(!state){stop=true;break;}
                stats[j+1]++;
            }
            if(!stop)info(T,A);
        }
        cases++;
        if(cases%100==0){cerr<<"step "<<cases<<" t "<<double(clock())/CLOCKS_PER_SEC<<" counts";for(auto x:stats)cerr<<" "<<x;cerr<<"\n";}
    }
    cerr<<"end "<<cases<<" t "<<double(clock())/CLOCKS_PER_SEC<<" counts";for(auto x:stats)cerr<<" "<<x;cerr<<"\n";
    return 0;
}
