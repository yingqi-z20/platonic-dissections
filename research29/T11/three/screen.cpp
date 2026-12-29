#define NO_EXPAND_MAIN
#include "expand.cpp"
#define NO_FILTER_MAIN
#include "domain.cpp"
int main(int argc,char**argv){
    assert(argc>=5);init();
    int n=atoi(argv[1]),mode=atoi(argv[2]),depth=atoi(argv[3]),limit=atoi(argv[4]);
    map<Shape,Pattern> all;
    Filter s;array<int,3> tally{};
    Shape A;X u,w;int j,a,c=0;
    Grid g;Off last{};
    while(cin>>A[0]>>A[1]>>A[2]>>j>>a){
        for(int &z:u)cin>>z;for(int &z:w)cin>>z;
        X key{j,a,0,0};if(last!=Off{key,u,w}){
            Extended cone;cone.make(j,a,u,w);
            cone.expand(g,mode,depth,limit);last=Off{key,u,w};
            s.required.clear();
            for(auto x:g.rows)s.required.push_back(cone.inside(x));
        }
        int b=s.test(g,all.try_emplace(A,A).first->second,n);
        tally[b]++;
        if(b){
            for(auto t:A)cout<<t<<" ";cout<<j<<" "<<a;for(int z:u)cout<<" "<<z;for(int z:w)cout<<" "<<z;cout<<"\n";
        }
        if(++c%500==0)cerr<<c<<" solved "<<tally[0]<<" feasible "<<tally[1]<<" unknown "<<tally[2]<<" t "<<double(clock())/CLOCKS_PER_SEC<<"\n";
    }
    cerr<<c<<" solved "<<tally[0]<<" feasible "<<tally[1]<<" unknown "<<tally[2]<<" t "<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
