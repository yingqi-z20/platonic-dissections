// Move the forced minimum of prototype coordinate a into all three offsets.
#define NO_SOLO_MAIN
#include "solo.cpp"
struct Absorb:DoubleCone{
    L total=H;
    void initdata(int j,int a,X u,X w,int q){
        make(j,a,u,w);
        int g=0;while(perms[g][0]!=a)g++;
        L fix=-H;for(auto z:d[g][2])fix+=z;
        int k=0;while(perms[k][0]!=q)k++;
        fix+=H;for(auto z:d[k][2])fix-=z;
        total=H+fix;
        assert(nonnegative(fix));
        for(g=0;g<24;g++)for(int i=0;i<3;i++)if(perms[g][1+i]==a)for(int r=0;r<3;r++)d[g][r][i]+=fix;
    }
    void build2(Grid&g,int mode){
        set<Key> base;
        for(auto&T:d)for(auto x:T)base.insert(x);
        auto keep=base;
        auto ok=[&](Key t){
            for(auto s:t)if(!nonnegative(s))return false;
            return nonnegative(total-t[0]-t[1]-t[2]);
        };
        if(mode&1){
            for(auto x:base)for(auto y:base){
                Key a{};
                for(int l=0;l<3;l++)if(nonnegative(x[l]-y[l]))a[l]=x[l]-y[l];
                if(ok(a))keep.insert(a);
            }
        }
        if(mode&2){
            auto before=keep;
            for(auto x:before)for(auto&T:d)for(auto z:T){
                Key y=minuskey(x,z);
                if(!ok(y))continue;
                for(auto d:T)if(ok(pluskey(y,d)))keep.insert(pluskey(y,d));
            }
        }
        if(mode&4){
            set<L> small;
            for(auto x:base)for(auto t:x)if(t!=total)small.insert(t);
            for(auto a:small)for(auto b:small)for(auto c:small)if(ok({a,b,c}))keep.insert({a,b,c});
        }
        g.compile(keep,d,[&](L x){return possible(x);});
    }
};
#ifndef NO_CENTER_MAIN
int main(int argc,char**argv){
    init();int cap=atoi(argv[1]),mode=atoi(argv[2]);
    Shape A;int j,a;X u,w;Abstract test;
    int n=0,sat=0,left=0;
    while(cin>>A[0]>>A[1]>>A[2]>>j>>a){
        for(int &x:u)cin>>x;for(int&x:w)cin>>x;
        Absorb cone;cone.initdata(j,a,u,w,input(A[2]));Grid g;
        cone.build2(g,mode);
        int r=test.test(g,A,cap);n++;
        if(r){
            sat+=r==1;left++;
            for(int q:A)cout<<q<<" ";cout<<j<<" "<<a;
            for(int x:u)cout<<" "<<x;for(int x:w)cout<<" "<<x;cout<<"\n";
        }
        if(n%2500==0)cerr<<n<<" left "<<left<<" sat "<<sat<<" t "<<double(clock())/CLOCKS_PER_SEC<<"\n";
    }
    cerr<<n<<" left "<<left<<" sat "<<sat<<" t "<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
#endif
