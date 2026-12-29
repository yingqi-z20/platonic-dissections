#define NO_EXPAND_MAIN
#include "expand.cpp"
bool regular(Mask G){
    int a=0;
    for(Mask m=G;m;m&=m-1)a|=1<<perms[__builtin_ctz(m)][0];
    return a==15;
}
int main(int argc,char**argv){
    assert(argc>=6);init();int cap=atoi(argv[1]),mode=atoi(argv[2]),depth=atoi(argv[3]),limit=atoi(argv[4]);
    int screen=atoi(argv[5]);auto all=shapes({4,4,3});auto sets=ranks();
    long long n[7]{};Conditional test;
    for(int j=0;j<2;j++)for(int a=0;a<4;a++){
        for(auto w:sets){
            if(*min_element(w.begin(),w.end())!=1||w[a]!=1)continue;
            int low=10;for(int i=0;i<4;i++)if(i!=a)low=min(low,w[i]);
            if(low!=1)continue;
            vector<Shape> choices;
            for(auto A:all)if(regular(A[0])&&regular(A[1])&&w[input(A[2])]==1)choices.push_back(A);
            if(choices.empty())continue;
            for(auto u:sets){
                if(count(u.begin(),u.end(),0)==0)continue;
                if(screen&&count(u.begin(),u.end(),0)!=screen)continue;
                Extended cone;cone.make(j,a,u,w);Grid g,h,z;
                cone.build2(g,0);
                for(auto A:choices){
                    n[0]++;if(!test.test(g,A,12))continue;
                    n[1]++;
                    if(h.inc.empty())cone.build2(h,1);
                    if(!test.test(h,A,12))continue;
                    n[2]++;
                    if(z.inc.empty())cone.expand(z,mode,depth,limit);
                    int r=test.run(cone,z,A,cap);
                    if(!r)continue;
                    n[3]++;n[3+r]++;
                    for(int x:A)cout<<x<<" ";cout<<j<<" "<<a;
                    for(int x:u)cout<<" "<<x;for(int x:w)cout<<" "<<x;cout<<"\n";
                }
            }
            cout<<flush;
        }
        cerr<<"j a "<<j<<" "<<a<<" tested "<<n[0]<<" first "<<n[1]<<" next "<<n[2]<<" left "<<n[3]<<" sat "<<n[4]<<" budget "<<n[5]<<" time "<<double(clock())/CLOCKS_PER_SEC<<"\n";
    }
}
