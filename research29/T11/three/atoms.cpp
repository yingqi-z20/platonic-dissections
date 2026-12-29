// Universal corner coordinates in the positive linear span of atoms.
#define NO_GENERAL_MAIN
#include "general.cpp"
#include <unordered_map>
using L=long long;
using Key=array<L,3>;
Key minuskey(Key a,Key b){for(int i=0;i<3;i++)a[i]-=b[i];return a;}
Key pluskey(Key a,Key b){for(int i=0;i<3;i++)a[i]+=b[i];return a;}
struct Grid{
    struct Move{int pos[3];int g;};
    vector<Move> moves;
    using Inc=array<vector<int>,3>;
    vector<Inc> inc;
    int npos;
    vector<Key> rows;
    L wt[10]{};
    int r;
    bool possible(L x)const{
        if(!x)return true;
        for(int i=0;i<r;i++){
            int d=(int)((x+16)&31)-16;
            if(d>0)return true;
            x=(x-d)/32;
        }
        assert(!x);
        return false;
    }
    void build(vector<array<int,3>> T,int mode=0){
        r=T.size();assert(1<=r&&r<=10);
        rows.clear();moves.clear();inc.clear();
        wt[0]=1;for(int i=1;i<r;i++)wt[i]=32*wt[i-1];
        Key d[24][3]{};
        for(int g=0;g<24;g++)for(int i=0;i<3;i++){
            for(int j=0;j<3;j++)for(int b=0;b<r;b++)if(perms[g][i+1]==T[b][j])d[g][j][i]+=wt[b];
        }
        set<Key> keep;
        keep.insert(Key{});
        for(int g=0;g<24;g++)for(int j=0;j<3;j++)keep.insert(d[g][j]);
        if(mode>=1){
            int s=1<<(2*r);
            for(int i=0;i<s;i++){
                Key x{};
                for(int b=0;b<r;b++){int k=i>>(2*b)&3;if(k)x[k-1]+=wt[b];}
                keep.insert(x);
            }
        }
        rows.assign(keep.begin(),keep.end());
        inc.resize(rows.size());
        map<Key,int> ids;
        for(auto a:rows){int n=ids.size();ids[a]=n;}
        set<pair<int,Key>> known;
        for(auto x:rows)for(int g=0;g<24;g++)for(int j=0;j<3;j++){
            Key y=minuskey(x,d[g][j]);
            if(!possible(y[0])||!possible(y[1])||!possible(y[2]))continue;
            if(!known.emplace(g,y).second)continue;
            Move m{};m.g=g;
            for(int k=0;k<3;k++){
                Key z=pluskey(y,d[g][k]);int n=ids.size();
                int p=ids.emplace(z,n).first->second;
                m.pos[k]=p;
                if(p<(int)rows.size())inc[p][k].push_back(moves.size());
            }
            moves.push_back(m);
        }
        npos=ids.size();
    }
};
struct Abstract{
    const Grid* grid;
    vector<Mask> used;
    Mask cells[24][3];
    vector<int> plan;
    int budget;
    void prepare(const Grid& data,Shape A){
        grid=&data;used.assign(data.npos,0);
        for(int g=0;g<24;g++)for(int k=0;k<3;k++)cells[g][k]=product(A[k],g);
        plan.clear();
    }
    bool ok(int z){
        auto&m=grid->moves[z];
        for(int j=0;j<3;j++)if(used[m.pos[j]]&cells[m.g][j])return false;
        return true;
    }
    void flip(int z){
        auto&m=grid->moves[z];for(int i=0;i<3;i++)used[m.pos[i]]^=cells[m.g][i];
    }
    void add(int z){flip(z);plan.push_back(z);}
    void undo(int n){while((int)plan.size()>n){flip(plan.back());plan.pop_back();}}
    struct Options{int size;int opt[11];};
    int solve(){
        if(--budget<0)return 2;
        Options best;
        for(;;){
            size_t prev=plan.size();
            best.size=12;
            for(int r=0;r<(int)grid->inc.size();r++){
                Mask avail=ALL^used[r];
                if(!avail)continue;
                Options c[24]{};
                for(int k=0;k<3;k++)for(int z:grid->inc[r][k]){
                    Mask row=cells[grid->moves[z].g][k];
                    if(!(row&avail)||!ok(z))continue;
                    for(;row;row&=row-1){
                        auto&l=c[__builtin_ctz(row)];assert(l.size<11);l.opt[l.size++]=z;
                    }
                }
                for(Mask rest=avail;rest;rest&=rest-1){
                    auto&l=c[__builtin_ctz(rest)];
                    if(!l.size)return 0;
                    if(l.size==1){
                        int z=l.opt[0];if(!ok(z))return 0;
                        add(z);break;
                    }else if(l.size<best.size)best=l;
                }
            }
            if(prev==plan.size())break;
        }
        if(best.size==12)return 1;
        int save=plan.size();
        for(int i=0;i<best.size;i++){
            add(best.opt[i]);int a=solve();if(a)return a;
            undo(save);
        }
        return 0;
    }
    int test(const Grid& data,Shape A,int b){
        prepare(data,A);budget=b;return solve();
    }
};
using Atoms=vector<array<int,3>>;
Off summary(const Atoms& t){
    Off a{};for(auto row:t)for(int j=0;j<3;j++)a[j][row[j]]++;
    return a;
}
#ifndef NO_ATOM_MAIN
int main(int argc,char**argv){
    assert(argc>1);init();
    int p=atoi(argv[1]),budget=argc>2?atoi(argv[2]):100;
    auto shapeset=shapes({p/100,(p/10)%10,p%10});
    vector<Shape> trial;
    for(auto a:shapeset)if(rankcheck(Off{},a))trial.push_back(a);
    cerr<<"orientations "<<shapeset.size()<<" rank0 "<<trial.size()<<"\n";
    int cnt[5][5]{};
    Grid grids[2];Abstract solve;
    for(int mask=1;mask<16;mask++)if(__builtin_popcount(mask)>=2){
        int k=__builtin_popcount(mask);
        for(int j=0;j<3;j++)for(int a=0;a<4;a++)for(int b=0;b<4;b++)if(a!=b){
            Atoms t;
            for(int i=0;i<4;i++)if(mask>>i&1){
                array<int,3> u{};u[j]=i;u[(j+1)%3]=a;u[(j+2)%3]=b;t.push_back(u);
            }
            Off T=summary(t);int ready=0;
            for(auto A:trial)if(reaches(T,A,k)){
                if(ready==0){grids[0].build(t);ready++;}
                cnt[k][0]++;
                int v=solve.test(grids[0],A,budget);if(!v)continue;
                cnt[k][1]++;
                if(ready==1){grids[1].build(t,1);ready++;}
                v=solve.test(grids[1],A,budget);
                if(!v)continue;
                cnt[k][2]++;if(v==1)cnt[k][3]++;
                info(T,A);
            }
        }
        cerr<<"mask "<<mask<<" time "<<double(clock())/CLOCKS_PER_SEC<<"\n";
    }
    for(int k=2;k<=4;k++)cerr<<"support "<<k<<" tested "<<cnt[k][0]<<" after sparse "<<cnt[k][1]<<" after general "<<cnt[k][2]<<" feasible "<<cnt[k][3]<<"\n";
}
#endif
