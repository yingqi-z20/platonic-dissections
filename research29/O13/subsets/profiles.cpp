#include "../certificate/probe.hpp"
#include <fstream>
#include <ctime>
struct Result:Block{
    U options=0; long long count=0;
    Result(U m):Block(m){
        set<U> S;
        for(int i=0;i<48;i++)if(S.insert(slot[i]).second)options|=bit(i);
    }
    void test(U t){
        if(!t){count++;return;}
        for(U p=by[top(t)]&options;p;p&=p-1){
            U s=slot[top(p)];
            if(!(s&~t))test(s^t);
        }
    }
};
int main(int argc,char**argv){
    init();
    for(int i=1;i<argc;i++){
        ifstream f(argv[i]); U m,d; int a,b;
        map<pair<int,long long>,int> C;
        while(f>>m>>d>>a>>b){
            Result u(m);u.test(ALL);
            C[{a,u.count}]++;
        }
        cout<<argv[i]<<" "<<C.size()<<endl;
        for(auto [q,t]:C)cout<<q.first<<" "<<q.second<<" "<<t<<endl;
    }
}
