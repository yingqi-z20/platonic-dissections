#define FLOW_LIB
#include "flow.cpp"
struct Scan:Flow{
    void scan(){
        for(int l:{1,6,40,300,2500,11*n})fix(l,false);
        for(int q=0;q<2;q++){
            int i=0;
            map<int,int>hist;
            for(int a:hole[q].site){
                more(a,1000,false,false);hist[min(1000,avail)]++;
                if(avail<200&&i++<7){
                    int u=a/11;auto x=Xs[u];
                    cout<<a<<" (";for(int p:x)cout<<p<<" ";cout<<") t="<<t[u]<<" label "<<a%11<<" short "<<avail<<" mass "<<need[a]<<"\n";
                }
            }
            cout<<N<<" m "<<m<<" C "<<C<<" side "<<q<<" deficit "<<hole[q].total<<" size ";
            int j=0;for(auto [a,v]:hist){if(++j<=15||a==1000)cout<<a<<":"<<v<<" ";}cout<<"\n";
        }
    }
};
int main(int argc,char**argv){
    Scan t;t.N=stoi(argv[1]);t.S=2;t.Z=3;t.m=stoi(argv[2]);t.C=stoi(argv[3]);
    pick.state=335;t.init(argv[4],.09);t.scan();
}
