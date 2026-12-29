// Search all triples of right cosets with specified subgroup orders.
#define main scan_example_main
#include "scan.cpp"
#undef main
vector<Shape> shapes(array<int,3> k){
    vector<Mask> cs[3];
    for(int i=0;i<3;i++)for(Mask m:sub(k[i])){
        auto c=cosets(m);
        cs[i].insert(cs[i].end(),c.begin(),c.end());
    }
    vector<Shape> result;
    set<Shape> seen;
    for(Mask x:cs[0])for(Mask y:cs[1])for(Mask z:cs[2]){
        Shape a={x,y,z};
        if(seen.count(a))continue;
        result.push_back(a);
        for(int p=0;p<24;p++)for(int q=0;q<24;q++){
            Shape b{};
            for(int i=0;i<3;i++)for(Mask r=a[i];r;r&=r-1)b[i]|=1u<<mul[p][mul[__builtin_ctz(r)][q]];
            seen.insert(b);
            if(k[0]==k[1]){swap(b[0],b[1]);seen.insert(b);}
        }
    }
    assert(seen.size()==cs[0].size()*cs[1].size()*cs[2].size());
    return result;
}
int isvertex(X x,int h){return find(x.begin(),x.end(),h)-x.begin();}
bool reaches(Off T,Shape A,int h){
    Mask p=0;
    for(int j=0;j<3;j++){
        int u=isvertex(T[j],h);if(u==4)continue;
        for(Mask m=A[j];m;m&=m-1)p|=1<<perms[__builtin_ctz(m)][u];
    }
    return p==15;
}
// At any t the four rows of M(t) cannot have three independent differences.
// Arithmetic here only discards a table if a minor is nonzero modulo p.
bool rankcheck(Off T,Shape A){
    constexpr int mod=10007;
    for(int val:{2,13}){
        int pow[64]={1};for(int i=1;i<64;i++)pow[i]=pow[i-1]*val%mod;
        int c[4][4]={};
        for(int i=0;i<3;i++)for(Mask t=A[i];t;t&=t-1){
            auto &p=perms[__builtin_ctz(t)];
            for(int j=0;j<4;j++)c[p[j]][j]+=pow[T[i][j]];
        }
        for(int i=0;i<3;i++)for(int j=0;j<4;j++)c[i][j]=(c[i][j]-c[3][j])%mod;
        for(int j=0;j<4;j++){
            long long d=0;
            for(int x=0;x<3;x++){
                int a=(j+1+x)%4,b=(j+1+(x+1)%3)%4,e=(j+1+(x+2)%3)%4;
                d+=1LL*c[0][a]*(c[1][b]*c[2][e]-c[2][b]*c[1][e]);
            }
            if(d%mod)return false;
        }
    }
    return true;
}
#ifndef NO_GENERAL_MAIN
int main(int argc,char**argv){
    if(argc<3)return 1;
    int h=atoi(argv[1]),mode=atoi(argv[2]),cap=argc>3?atoi(argv[3]):36,lim=argc>4?atoi(argv[4]):min(11,2*h);
    array<int,3> k={mode/100,(mode/10)%10,mode%10};
    assert(k[0]+k[1]+k[2]==11&&h<=20&&h>0&&lim<=11);
    init();
    auto orientations=shapes(k);
    cerr<<"orders "<<mode<<" h "<<h<<" shapes "<<orientations.size()<<"\n";
    auto pts=points(h);
    vector<int> steps={0,1,2,3,h-1,h,h+1,lim};
    sort(steps.begin(),steps.end());steps.erase(unique(steps.begin(),steps.end()),steps.end());
    while(steps.back()>lim)steps.pop_back();
    vector<long long> nums(steps.size()+3);
    int counter=0;
    for(auto A:orientations){
        for(int j=0;j<3;j++)for(int v=0;v<4;v++){
            X u{};u[v]=h;
            for(auto t:pts)if(t!=u)for(auto w:pts){
                if(w==u||w==t||min(w[v],t[v])>0)continue;
                Off T;
                T[j]=u;T[(j+1)%3]=t;T[(j+2)%3]=w;
                if(isvertex(w,h)<4&&isvertex(t,h)<4)continue;
                if((j>0&&isvertex(T[0],h)<4)||(j>1&&isvertex(T[1],h)<4))continue;
                int d=h;for(int r:t)d=gcd(d,r);for(int r:w)d=gcd(d,r);
                if(d>1)continue;
                nums[0]++;
                if(!reaches(T,A,h))continue;
                nums[1]++;
                if(!rankcheck(T,A))continue;
                nums[2]++;
                S.prepare(T,A);
                bool reject=false;int l=3;
                for(int b:steps){
                    if(!S.trial(b,cap)){reject=true;break;}
                    nums[l++]++;
                }
                if(!reject)info(T,A);
            }
        }
        if(++counter%20==0||counter==int(orientations.size())){
            cerr<<"shape "<<counter<<" sec "<<double(clock())/CLOCKS_PER_SEC<<" counts";
            for(auto t:nums)cerr<<" "<<t;
            cerr<<"\n";
        }
    }
    return 0;
}
#endif
