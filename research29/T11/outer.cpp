// Save only type changes relative to the deterministic starting table. The
// actual matching reconstructed from them is later checked with 24-bit masks.
#define PORTS_LIBRARY
#include "ports.cpp"
int main(int argc,char**argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==8);
    string mode=argv[1];int tag=stoi(argv[2]),width=stoi(argv[6]),radius=stoi(argv[7]);
    Ports s;s.build(tag,argv[3]);s.init(width,radius);
    if(mode=="record"){
        ifstream in(argv[4]);assert(in);
        vector<int> diff;
        for(int u=0;u<s.M;u++){
            char h;in>>h;assert(in);
            bool b=h=='.';
            if(!b){in>>h>>h;assert(in);}
            if(s.V[u].type!=b){
                assert(s.V[u].fixed<0);diff.push_back(u);
            }
        }
        char h;assert(!(in>>h));
        ofstream out(argv[5]);assert(out);
        out<<tag<<" "<<width<<" "<<radius<<" "<<diff.size()<<"\n";
        for(int u:diff)out<<u<<"\n";
        out.close();assert(out);return 0;
    }
    assert(mode=="play");
    ifstream in(argv[4]);int l,d,r,n;
    in>>l>>d>>r>>n;assert(in&&l==tag&&d==width&&r==radius&&n>=0&&n<=s.M);
    int prev=-1;s.cap=1;
    for(int i=0;i<n;i++){
        int u;in>>u;assert(in&&u>prev&&u<s.M&&s.V[u].fixed<0);
        s.change(u);s.commit();prev=u;
    }
    char ch;assert(!(in>>ch));
    s.cap=48;s.global(60);s.drain(0);s.drain(1);
    assert(s.un(0)==0&&s.un(1)==0);
    s.output(argv[5]);
}
