// Continuous translations with exactly two of the three shifts at vertices.
#include "abstract.hpp"
// x is the list of ranks of the positive coordinates, with zero for zero.
vector<X> ranks(){
    vector<X> r;
    for(int a=0;a<625;a++){
        X t{};int n=a,s=0,mask=0;
        for(int&x:t){x=n%5;n/=5;mask|=1<<x;s+=(x>0);}
        if(s>=2&&((mask|1)&((mask|1)+1))==0)r.push_back(t);
    }
    assert(r.size()==145);
    return r;
}
struct Simple{
    int k;
    L h;
    Key d[24][3];
    bool allowed(L x)const{
        if(!x)return true;
        for(int i=0;i<k;i++){
            int a=((x+32)&63)-32;
            if(a>0)return true;
            x=(x-a)/64;
        }
        assert(!x);return false;
    }
    bool nonneg(L x)const{return !x||!allowed(-x);}
    void make(X rank,int j,int v,int w){
        k=*max_element(rank.begin(),rank.end());
        L r[5]{};for(int i=1;i<=k;i++)r[i]=r[i-1]+(1LL<<(6*(i-1)));
        h=0;for(int x:rank)h+=r[x];
        L u[3][4]{};u[(j+1)%3][v]=u[(j+2)%3][w]=h;
        for(int i=0;i<4;i++)u[j][i]=r[rank[i]];
        for(int g=0;g<24;g++)for(int a=0;a<3;a++)for(int i=0;i<3;i++)d[g][a][i]=u[a][perms[g][i+1]];
    }
    void build(Grid& grid,int level){
        set<Key> keep;
        for(auto &T:d)for(auto z:T)keep.insert(z);
        if(level>0){
            auto seed=keep;
            for(auto x:seed)for(auto &T:d)for(auto z:T){
                auto y=minuskey(x,z);
                if(nonneg(y[0])&&nonneg(y[1])&&nonneg(y[2])){
                    for(auto v:T)keep.insert(pluskey(y,v));
                }
            }
        }
        grid.compile(keep,d,[&](L x){return allowed(x);});
    }
};
#ifndef NO_ORDER_MAIN
int main(int argc,char**argv){
    assert(argc>=2);init();
    int p=atoi(argv[1]),budget=argc>2?atoi(argv[2]):34;
    assert(p==632||p==443);
    auto orientations=shapes({p/100,(p/10)%10,p%10});
    auto orders=ranks();
    Abstract solver;
    long long n[6]{};
    for(int j=0;j<3;j++)for(int v=0;v<4;v++)for(int w=0;w<4;w++)if(v!=w){
        Off t{};t[(j+1)%3][v]=t[(j+2)%3][w]=1;
        vector<Shape> eligible;
        for(auto a:orientations)if(reaches(t,a,1)&&rankcheck(Off{},a))eligible.push_back(a);
        for(auto r:orders){
            Simple s;s.make(r,j,v,w);
            Grid grid,larger;
            if(eligible.empty())continue;
            s.build(grid,0);
            for(auto A:eligible){
                n[0]++;
                if(!solver.test(grid,A,budget))continue;
                n[1]++;
                if(larger.inc.empty())s.build(larger,1);
                int b=solver.test(larger,A,budget);
                if(!b)continue;
                n[2]++;n[2+b]++;
                for(int u:A)cout<<u<<" ";
                cout<<j<<" "<<v<<" "<<w;for(int x:r)cout<<" "<<x;cout<<"\n";
            }
        }
        cerr<<"group v w "<<j<<" "<<v<<" "<<w<<" tested "<<n[0]<<" after first "<<n[1]<<" after second "<<n[2]<<" sat "<<n[3]<<" undecided "<<n[4]<<" sec "<<double(clock())/CLOCKS_PER_SEC<<"\n";
    }
}
#endif
