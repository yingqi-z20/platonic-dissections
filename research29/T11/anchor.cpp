// Insert a forced-apex solution, optionally fixing the types at the inner sites.
#define PRESSURE_LIBRARY
#include "pressure.cpp"
struct Anchor:Pressure{
    int site(istream &f){
        X x={};
        for(int j=0;j<3;j++)f>>x[axis[j]];
        x[v]=N-x[0]-x[1]-x[2]-x[3];
        assert(index(x)>=0);
        return index(x);
    }
    void install(const string&fn,int cut,int keep){
        ifstream f(fn);assert(f);
        int n,e;f>>n>>e;
        for(int i=0;i<n;i++){
            int u=site(f),ty;f>>ty;
            assert(ty!=V[u].type);
            change(u);commit();
        }
        vector<pair<int,int>> pinned;
        auto protect=[&](int u){
            auto &z=V[u];
            if(N-z.x[v]<=cut)z.fixed=z.type;
        };
        for(int i=0;i<e;i++){
            int u=site(f),g;f>>g;
            int a=step[g].a,p=11*u+a;
            int j=0;while(slotEdge[a][j]!=g)j++;
            int b=neighbor(p,j);assert(b>=0);
            assert(!V[u].type&&V[b/11].type);
            if(mate[p]!=b){
                if(mate[p]>=0)set(mate[p],-2);
                if(mate[b]>=0)set(mate[b],-2);
                set(p,b);set(b,p);
            }
            protect(u);protect(b/11);
            pinned.emplace_back(p,b);
            commit();
        }
        for(auto [p,b]:pinned){
            assert(mate[p]==b&&mate[b]==p);
            bool critical = keep==-2;
            if(critical){
                for(int k:axis)if(V[p/11].x[k]>8)critical=false;
                critical=critical&&(*min_element(V[p/11].x,V[p/11].x+4)<2);
            }
            if(critical||(keep>=0&&N-V[p/11].x[v]<=keep)){
                V[p/11].fixed=0;V[b/11].fixed=1;
                mask[p/11]|=1<<(p%11);mask[b/11]|=1<<(b%11);
                original[p/11][p%11]=char(sg[p%11][b%11-3]+65);
                mate[p]=mate[b]=OFF;
            }
        }
        cerr<<"installed changes "<<n<<" pinned "<<e<<" free "<<count(0)<<" "<<count(1)<<"\n";
    }
};
#ifndef ANCHOR_LIBRARY
int main(int argc,char**argv){
    if(argc<14)return 2;
    rnd.x=argc>14?atoi(argv[14]):1781;
    Anchor s;
    s.load(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),argv[4]);
    s.cap=atoi(argv[10]);
    s.install(argv[11],atoi(argv[12]),atoi(argv[13]));
    s.go(argv[5],atoi(argv[6]),atof(argv[7]),atof(argv[8]),atof(argv[9]),atoi(argv[10]));
}
#endif
