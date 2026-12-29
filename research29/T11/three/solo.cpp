// Four + four + three, one vertex shift. Use independent positive gaps
// subject to the two sums being equal to the common total h.
#define NO_ORDER_MAIN
#include "ordered.cpp"
struct DoubleCone{
    using Coeff=array<int,8>;
    static const L H=12;
    Key d[24][3];
    int used=1,s[8]{},group[8]{};
    bool possible(L x)const{
        if(!x)return true;
        int p[3]{};
        p[0]=12*(((x+128)&255)-128);x=(x-p[0]/12)/256;
        for(int i=1;i<used;i++){
            int c=int((x+128)&255)-128;x=(x-c)/256;
            p[group[i]]=max(p[group[i]],12*c/s[i]);
        }
        assert(!x);
        return p[0]+p[1]+p[2]>0;
    }
    bool nonnegative(L x)const{return x==0||!possible(-x);}
    // Coefficients in the basis h, gaps between distinct positive values
    // in group one, then the corresponding gaps in group two. Unit is 1/12.
    void make(int j,int a,X u,X w){
        used=1;L t[3][4]{};t[j][a]=H;
        int k=0;
        for(auto r:{u,w}){
            int p=0,m=*max_element(r.begin(),r.end());
            for(int v:r)p+=v>0;
            L *z=t[k?2:1-j];k++;
            for(int i=0;i<4;i++)if(r[i])z[i]=12/p;
            for(int l=2;l<=m;l++){
                int n=0;for(int v:r)n+=v>=l;
                s[used]=n;group[used]=k;
                for(int i=0;i<4;i++)if(r[i])z[i]+=(12*(r[i]>=l)-12*n/p)*(1LL<<(8*used));
                used++;
            }
        }
        assert(used<=7);
        for(int g=0;g<24;g++)for(int b=0;b<3;b++)for(int i=0;i<3;i++)d[g][b][i]=t[b][perms[g][i+1]];
    }
    void build(Grid&g,int mode){
        set<Key> base;
        for(auto&T:d)for(auto x:T)base.insert(x);
        auto keep=base;
        if(mode>=1){
            for(auto x:base)for(auto y:base){
                Key a{};
                for(int l=0;l<3;l++)if(nonnegative(x[l]-y[l]))a[l]=x[l]-y[l];
                if(nonnegative(H-a[0]-a[1]-a[2]))keep.insert(a);
            }
        }
        g.compile(keep,d,[&](L x){return possible(x);});
    }
};
int input(Mask A){
    for(int q=0;q<4;q++){
        int s=0;
        for(Mask m=A;m;m&=m-1)s|=1<<perms[__builtin_ctz(m)][q];
        if(__builtin_popcount(s)==1)return q;
    }
    assert(false);return -1;
}
#ifndef NO_SOLO_MAIN
int main(int argc,char**argv){
    int budget=argc>1?atoi(argv[1]):8;
    init();auto all=shapes({4,4,3});auto sets=ranks();
    Abstract solver;
    long long n[6]{};
    for(int j=0;j<2;j++)for(int a=0;a<4;a++){
        Off raw{};raw[j][a]=1;vector<pair<Shape,int>> valid;
        for(auto A:all)if(reaches(raw,A,1)&&rankcheck(Off{},A))valid.emplace_back(A,input(A[2]));
        for(auto w:sets){
            int low=10;
            for(int i=0;i<4;i++)if(i!=a)low=min(low,w[i]);
            if(w[a]>low)continue;
            vector<Shape> choices;
            for(auto [A,q]:valid)if(w[a]<=w[q]&&w[q]<=low)choices.push_back(A);
            if(choices.empty())continue;
            for(auto u:sets){
                if(min(u[a],w[a]))continue;
                if(u==w&&*max_element(u.begin(),u.end())==1)continue;
                DoubleCone cone;cone.make(j,a,u,w);Grid one,two;
                cone.build(one,0);
                for(auto A:choices){
                    n[0]++;int c=solver.test(one,A,budget);
                    if(!c)continue;
                    n[1]++;
                    if(two.inc.empty())cone.build(two,1);
                    c=solver.test(two,A,budget);if(!c)continue;
                    n[2]++;n[2+c]++;
                    for(auto a:A)cout<<a<<" ";
                    cout<<j<<" "<<a;for(int z:u)cout<<" "<<z;for(int z:w)cout<<" "<<z;cout<<"\n";
                }
            }
        }
        cerr<<"peak "<<j<<" "<<a<<" after rank "<<n[0]<<" sparse "<<n[1]<<" pair "<<n[2]<<" sat "<<n[3]<<" undecided "<<n[4]<<" time "<<double(clock())/CLOCKS_PER_SEC<<"\n";
    }
}
#endif
