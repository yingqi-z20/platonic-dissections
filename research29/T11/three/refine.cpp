#define main scan_main
#include "scan.cpp"
#undef main
int main(int argc,char**argv){
    init();int in=0,out=0,unknown=0;
    Off w;Shape a;
    while(cin>>w[0][0]){
        for(int j=1;j<12;j++)cin>>w[j/4][j%4];
        for(Mask&m:a)cin>>m;
        assert(cin);
        S.prepare(w,a);in++;
        int r=S.trial(abs(atoi(argv[1])),atoi(argv[2]),atoi(argv[1])<0?-atoi(argv[1]):-1);
        if(r){out++;info(w,a);if(r==2)unknown++;}
    }
    cerr<<"test "<<argv[1]<<" before "<<in<<" after "<<out<<" unknown "<<unknown<<" t "<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
