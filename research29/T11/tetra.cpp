#define TETRA
#include "flex.cpp"
struct Initial{
    struct Move{int d[4],a,b;};
    Move move[24];
    string wall[4][120];
    string edge[4][4];
    int dx[4][4]{},dy[4][4]{};
    Initial(const string&name){
        ifstream in(name);assert(in);
        for(auto &m:move){
            for(int &d:m.d)in>>d;
            in>>m.a>>m.b;
        }
        for(auto &w:wall)for(auto &s:w)in>>s;
        int i,j;
        while(in>>i>>j){
            in>>dx[i][j]>>dy[i][j]>>edge[i][j];
            assert(int(edge[i][j].size())==dx[i][j]*dy[i][j]*11);
        }
    }
    int type(const int*x,int phase,int m)const{
        int ord[4]={0,1,2,3};
        for(int i=1;i<4;i++)for(int j=i;j>0 && x[ord[j]]<x[ord[j-1]];j--)swap(ord[j],ord[j-1]);
        int c=(x[1]+2*x[2]+3*x[3]+phase)%11;
        int a=ord[0],b=ord[1],i=min(a,b),j=max(a,b);
        if(x[b]<m && x[i]<dx[i][j]&&x[j]<dy[i][j])return edge[i][j][(x[i]*dy[i][j]+x[j])*11+c]-'0';
        return wall[a][min(x[a],119)][c]-'0';
    }
};
struct Tetra:Flex {
    int n;
    static int C3(int r){return r*(r-1)*(r-2)/6;}
    static int C2(int r){return r*(r-1)/2;}
    int id(int x,int y,int z)const{return C3(n+3)-C3(n-x+3)+C2(n-x+2)-C2(n-x-y+2)+z;}
    void generate(int N,int phase,int depth,const string &start){
        Initial init("tmp/seed");n=N;
        int count=C3(n+3);
        V.resize(count);
        int size=count*11;
        adj.resize(size);mate.assign(size,OFF);seen.assign(size,0);parent.resize(size);q.resize(size);
        for(int g=0;g<24;g++)G[init.move[g].a][init.move[g].b-3]=g;
        int u=0;
        for(int x=0;x<=n;x++)for(int y=0;y<=n-x;y++)for(int z=0;z<=n-x-y;z++,u++){
            int r=n-x-y-z;
            Site &v=V[u];
            v={ {x,y,z,r},min({x,y,z,r})<2 ? 0:-1,0,0};
            v.type=init.type(v.x,phase,depth);
            for(auto &m:init.move){
                int i=x+m.d[0],j=y+m.d[1],k=z+m.d[2];
                if(min({i,j,k,r+m.d[3]})<2)continue;
                int a=11*u+m.a,b=11*id(i,j,k)+m.b;
                adj[a].add(b);adj[b].add(a);
            }
        }
        assert(u==count);
        initialize(start);
    }
};
#ifndef TETRA_LIBRARY
int main(int argc,char **argv){
    if(argc<4){cerr<<"tetra N prefix seconds [seed heat w lim mode phase depth resume]\n";return 2;}
    rnd.x=argc>4?atoll(argv[4]):1;
    Tetra g;g.prefix=argv[2];g.generate(atoi(argv[1]),argc>9?atoi(argv[9]):0,argc>10?atoi(argv[10]):120,argc>11?argv[11]:"");
    g.search(atof(argv[3]),argc>5?atof(argv[5]):.20,argc>6?atof(argv[6]):2.2,argc>7?atoi(argv[7]):36,argc>8?atoi(argv[8]):2);
}
#endif
