#define QUICK_LIB
#include "quick.cpp"
int main(int argc,char**argv){
    static Quick t;assert(argc==3);t.setup(stoi(argv[1]));t.labs.init();
    int bit;
    while(cin>>bit){
        for(int j=1;j<7;j++)cin>>bit;
        for(int i=0;i<11;i++)cin>>t.historyW[i]>>t.historyG[i];assert(cin);
        for(int N:{8,9,10}){
            bool ok=t.layerTest.check(t,N,stoi(argv[2]));
            cout<<N<<" "<<ok<<" work "<<t.layerTest.work<<" remain "<<t.layerTest.freeCount<<endl;
        }
    }
}
