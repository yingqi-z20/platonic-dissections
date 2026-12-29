#define QUICK_LIB
#include "quick.cpp"
int main(int argc,char**argv){
    static Quick t;assert(argc==3);ios::sync_with_stdio(false);cin.tie(nullptr);
    t.setup(stoi(argv[1]));t.limit=stoll(argv[2]);
    array<int,7>b;int n=0,k=0,h=0;
    while(cin>>b[0]){
        for(int i=1;i<7;i++){cin>>b[i];assert(cin);}
        if(t.pass(b)){
            if(t.tests>t.limit){h++;continue;}
            k++;
#ifdef COVER
            cerr<<"terminal "<<t.tests<<" cost "<<t.cv.cost<<" visited "<<t.all<<endl;
#endif
            for(int i=0;i<7;i++)cout<<b[i]<<' ';
            for(int i=0;i<11;i++)cout<<t.historyW[i]<<' '<<t.historyG[i]<<' ';
            cout<<endl;
        }
        ++n;
    }
    cerr<<n<<" tested "<<k<<" rank "<<h<<" budget"<<endl;
}
