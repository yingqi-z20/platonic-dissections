#define NO_CENTER_MAIN
#include "center.cpp"
bool transitive(Mask G){
    int seen=0;
    for(Mask m=G;m;m&=m-1)seen|=1<<perms[__builtin_ctz(m)][0];
    return seen==15;
}
int main(int argc,char**argv){
    assert(argc>=2);int cap=atoi(argv[1]),mode=argc>2?atoi(argv[2]):7;
    init();auto all=shapes({4,4,3});auto sets=ranks();
    long long n[5]{};
    Abstract test;
    for(int j=0;j<2;j++)for(int a=0;a<4;a++){
        Off raw{};raw[j][a]=1;
        for(auto w:sets){
            int low=(a+1)%4;
            for(int k=0;k<4;k++)if(k!=a&&w[k]<w[low])low=k;
            if(w[a]>w[low])continue;
            vector<Shape> choices;
            for(auto A:all)if(reaches(raw,A,1)&&rankcheck(Off{},A)){
                int q=input(A[2]);
                if(w[a]>w[q]||w[q]>w[low])continue;
                if(transitive(A[1-j])&&count(w.begin(),w.end(),0)<2)continue;
                choices.push_back(A);
            }
            if(choices.empty())continue;
            for(auto u:sets){
                if(min(u[a],w[a]))continue;
                if(u==w&&*max_element(u.begin(),u.end())==1)continue;
                Absorb cone;cone.initdata(j,a,u,w,low);Grid g,f;
                cone.build2(g,0);
                for(auto A:choices){
                    n[0]++;
                    if(!test.test(g,A,cap))continue;
                    n[1]++;
                    if(f.inc.empty())cone.build2(f,mode);
                    int r=test.test(f,A,cap);
                    if(!r)continue;
                    n[2]++;n[2+r]++;
                    for(int q:A)cout<<q<<" ";cout<<j<<" "<<a;
                    for(int x:u)cout<<" "<<x;for(int x:w)cout<<" "<<x;cout<<"\n";
                }
            }
        }
        cerr<<"anchor "<<j<<" "<<a<<" after rank "<<n[0]<<" first "<<n[1]<<" final "<<n[2]<<" sat "<<n[3]<<" budget "<<n[4]<<" sec "<<double(clock())/CLOCKS_PER_SEC<<"\n";
    }
}
