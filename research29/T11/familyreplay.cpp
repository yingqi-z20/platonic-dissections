// A type set suffices. All internal matches are rebuilt from the base packing.
#define FAMILY_LIBRARY
#include "independent.cpp"
int main(int argc,char**argv){
    assert(argc==6);
    cin.tie(nullptr);ios::sync_with_stdio(false);
    string mode=argv[1];int which=stoi(argv[2]);Family s;
    s.build(which,argv[3]);s.protect(21,5);
    if(mode=="record"){
        ifstream full(argv[4]);assert(full);
        vector<int> flips;
        char e;
        for(int u=0;u<s.M;u++){
            full>>e;assert(full);bool t=e=='.';
            if(t!=s.V[u].type){assert(s.V[u].fixed<0);flips.push_back(u);}
            if(!t){full>>e>>e;assert(full);}
        }
        assert(!(full>>e));
        ofstream out(argv[5]);assert(out);
        out<<which<<" "<<flips.size()<<"\n";
        for(auto u:flips)out<<u<<"\n";
        out.close();assert(out);return 0;
    }
    assert(mode=="play");
    ifstream in(argv[4]);
    int tag,n;in>>tag>>n;assert(in&&tag==which&&0<=n&&n<=s.M);
    int last=-1;
    s.cap=1;
    for(int j=0;j<n;j++){
        int u;in>>u;assert(in&&u>last&&u<s.M&&s.V[u].fixed<0);
        s.change(u);s.commit();
        last=u;
    }
    char e;assert(!(in>>e));
    s.cap=40;
    s.global(60);
    assert(!s.count(0)&&s.count(1)%11==0);
    s.saveC(argv[5]);
}
