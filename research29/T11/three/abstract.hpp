// Universal corner coordinates in the positive linear span of atoms.
#define NO_GENERAL_MAIN
#include "general.cpp"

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
    template<class F>
    void compile(const set<Key>&keep,const Key (&d)[24][3],F possible){
        moves.clear();inc.clear();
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
