// Additional cover equations at other targets, whenever they are reached.
#define NO_CENTER_MAIN
#include "center.cpp"
struct Extended:Absorb{
    Key step[24][3];
    L ceiling;
    L lift(L x){
        L y=0;
        for(int i=0;i<used;i++){
            int a=((x+128)&255)-128;
            x=(x-a)/256;
            assert(abs(a)<=16);
            y+=a*(1LL<<(9*i));
        }
        assert(!x);return y;
    }
    bool possible9(L x)const{
        if(!x)return true;
        int p[3]{};
        p[0]=12*(((x+256)&511)-256);x=(x-p[0]/12)/512;
        for(int i=1;i<used;i++){
            int c=((x+256)&511)-256;x=(x-c)/512;
            p[group[i]]=max(p[group[i]],12*c/s[i]);
        }
        assert(!x);
        return p[0]+p[1]+p[2]>0;
    }
    bool nn(L t)const{return !t||!possible9(-t);}
    bool positive(Key x,bool force)const{
        for(L i:x)if(!(force?nn(i):possible9(i)))return false;
        return true;
    }
    bool inside(Key x)const{return positive(x,true)&&nn(ceiling-x[0]-x[1]-x[2]);}
    set<Key> base;
    void make(int j,int a,X u,X w){
        int low=(a+1)%4;
        for(int i=0;i<4;i++)if(i!=a&&w[i]<w[low])low=i;
        initdata(j,a,u,w,low);ceiling=lift(total);
        base.clear();
        for(int g=0;g<24;g++)for(int k=0;k<3;k++){
            for(int i=0;i<3;i++)step[g][k][i]=lift(d[g][k][i]);
            base.insert(step[g][k]);
        }
    }
    void expand(Grid&grid,int mode,int depth,int maxsize){
        assert(depth>=0&&depth<=4);
        set<Key> keep=base,added=base;
        if(mode&2)for(auto a:base)for(auto b:base){
            Key x=minuskey(a,b);for(L&t:x)if(!nn(t))t=0;
            if(inside(x))keep.insert(x);
        }
        for(int layer=1;layer<=depth;layer++){
            set<Key> more;
            for(auto x:added){
                for(auto &T:step)for(auto d:T){
                    auto y=minuskey(x,d);
                    if(!positive(y,!(mode&1)))continue;
                    for(auto t:T){
                        auto z=pluskey(y,t);
                        if((mode&4)&&!positive(z,true))continue;
                        if(!keep.count(z))more.insert(z);
                    }
                }
                if(keep.size()+more.size()>size_t(maxsize))break;
            }
            if(keep.size()+more.size()>size_t(maxsize))break;
            if(more.empty())break;
            keep.insert(more.begin(),more.end());
            added.swap(more);
        }
        grid.compile(keep,step,[&](L v){return possible9(v);});
    }
};
struct Conditional:Abstract{
    vector<char> required;
    int solve2(){
        if(--budget<0)return 2;
        Options best;
        for(;;){
            size_t prev=plan.size();
            best.size=12;
            for(int r=0;r<int(required.size());r++){
                if(!used[r]&&!required[r])continue;
                Mask avail=ALL^used[r];if(!avail)continue;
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
            add(best.opt[i]);int a=solve2();if(a)return a;
            undo(save);
        }
        return 0;
    }
    int run(const Extended&C,const Grid&grid,const Shape&A,int cap){
        prepare(grid,A);budget=cap;
        required.clear();
        for(auto x:grid.rows)required.push_back(C.inside(x));
        return solve2();
    }
};
#ifndef NO_EXPAND_MAIN
int main(int argc,char**argv){
    assert(argc>=6);init();int cap=atoi(argv[1]),mode=atoi(argv[2]),depth=atoi(argv[3]),limit=atoi(argv[4]);
    int screen=atoi(argv[5]);auto all=shapes({4,4,3});auto sets=ranks();
    long long n[7]{};Conditional solver;
    for(int j=0;j<2;j++)for(int a=0;a<4;a++){
        Off raw{};raw[j][a]=1;
        for(auto w:sets){
            int low=(a+1)%4;
            for(int k=0;k<4;k++)if(k!=a&&w[k]<w[low])low=k;
            if(w[a]>w[low])continue;
            vector<Shape> choices;
            for(auto A:all)if(reaches(raw,A,1)&&rankcheck(Off{},A)){
                int q=input(A[2]);if(w[a]>w[q]||w[q]>w[low])continue;
                int z=0;for(Mask m=A[1-j];m;m&=m-1)z|=1<<perms[__builtin_ctz(m)][0];
                bool special=z!=15||count(w.begin(),w.end(),0)>=2;
                if(screen==1&&!special)continue;
                if(screen==2&&special)continue;
                choices.push_back(A);
            }
            if(choices.empty())continue;
            for(auto u:sets){
                if(min(u[a],w[a]))continue;
                if(u==w&&*max_element(u.begin(),u.end())==1)continue;
                Extended cone;cone.make(j,a,u,w);
                Grid g,h,z;cone.build2(g,0);
                for(auto A:choices){
                    n[0]++;if(!solver.test(g,A,12))continue;
                    n[1]++;
                    if(h.inc.empty())cone.build2(h,1);
                    if(!solver.test(h,A,12))continue;
                    n[2]++;
                    if(z.inc.empty())cone.expand(z,mode,depth,limit);
                    int r=solver.run(cone,z,A,cap);
                    if(!r)continue;
                    n[3]++;n[3+r]++;
                    for(int p:A)cout<<p<<" ";cout<<j<<" "<<a;
                    for(int x:u)cout<<" "<<x;for(int x:w)cout<<" "<<x;cout<<"\n";
                }
            }
            cout<<flush;
            if(n[0]/20000>n[6]){n[6]=n[0]/20000;cerr<<"rows "<<n[0]<<" left "<<n[3]<<" sat "<<n[4]<<" sec "<<double(clock())/CLOCKS_PER_SEC<<"\n";}
        }
        cerr<<"anchor "<<j<<" "<<a<<" tested "<<n[0]<<" first "<<n[1]<<" second "<<n[2]<<" final "<<n[3]<<" sat "<<n[4]<<" capped "<<n[5]<<" sec "<<double(clock())/CLOCKS_PER_SEC<<"\n";
    }
}
#endif
