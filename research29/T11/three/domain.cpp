#ifndef NO_SOLO_MAIN
#define NO_SOLO_MAIN
#include "solo.cpp"
#endif
#include <unordered_map>
struct Pattern{
    Mask cell[24][3];
    int packet[24][3];
    vector<Mask> masks,covers;
    void next(Mask chosen,Mask used){
        if(used==ALL){covers.push_back(chosen);return;}
        int bit=1<<__builtin_ctz(used^ALL);
        for(int j=0;j<(int)masks.size();j++)if(!(used&masks[j])&&(masks[j]&bit)){
            next(chosen|(1<<j),used|masks[j]);
        }
    }
    Pattern(const Shape&A){
        for(int j=0;j<3;j++){
            map<Mask,int> lut;
            for(int g=0;g<24;g++){
                Mask m=product(A[j],g);cell[g][j]=m;
                if(!lut.count(m)){lut[m]=masks.size();masks.push_back(m);}
                packet[g][j]=lut.at(m);
            }
        }
        assert(masks.size()==20);next(0,0);assert(!covers.empty());
    }
};
struct Filter{
    const Grid* grid;const Pattern* pat;
    vector<signed char> alive;
    vector<int> log;
    vector<Mask> used,req;
    vector<char> required;
    int budget;
    int cnt=0;
    bool enabled(int i){
        auto &m=grid->moves[i];
        for(int j=0;j<3;j++)if(used[m.pos[j]]&pat->cell[m.g][j])return false;
        return true;
    }
    void flip(int i){
        auto&m=grid->moves[i];
        for(int j=0;j<3;j++){
            used[m.pos[j]]^=pat->cell[m.g][j];
            if(m.pos[j]<(int)req.size())req[m.pos[j]]^=1<<pat->packet[m.g][j];
        }
    }
    void take(int i){assert(alive[i]==1&&enabled(i));alive[i]=2;log.push_back(i);flip(i);}
    void ban(int i){assert(alive[i]==1);alive[i]=0;log.push_back(i);}
    void undo(size_t size){
        while(log.size()>size){
            int i=log.back();log.pop_back();
            if(alive[i]==2)flip(i);
            alive[i]=1;
        }
    }
    struct Choices{int n;int list[11];};
    int search(){
        if(--budget<0)return 2;
        Choices opt;
        for(;;){
            size_t before=log.size();opt.n=12;
            for(int row=0;row<int(req.size());row++){
                if(used[row]==ALL)continue;
                Choices packets[20]{};
                Mask present=req[row];
                for(int k=0;k<3;k++)for(int z:grid->inc[row][k])if(alive[z]==1&&enabled(z)){
                    int p=pat->packet[grid->moves[z].g][k];
                    present|=1u<<p;
                    auto &b=packets[p];assert(b.n<4);b.list[b.n++]=z;
                }
                Mask join=0,meet=~0u;
                for(Mask m:pat->covers)if(!(m&~present)&&!(req[row]&~m)){join|=m;meet&=m;}
                bool optional=!required.empty()&&!required[row]&&!req[row];
                if(!join&&!optional)return 0;
                for(Mask q=present&~join;q;q&=q-1){
                    auto &b=packets[__builtin_ctz(q)];for(int i=0;i<b.n;i++)ban(b.list[i]);
                }
                if(optional)continue;
                int forced=-1;
                for(Mask q=meet&~req[row];q;q&=q-1){
                    auto &b=packets[__builtin_ctz(q)];
                    assert(b.n);
                    if(b.n==1){forced=b.list[0];break;}
                    if(b.n<opt.n)opt=b;
                }
                if(forced>=0){take(forced);continue;}
                if(opt.n>2){
                    for(Mask b=ALL^used[row];b;b&=b-1){
                        Mask bit=b&-b;
                        Choices p{};bool skip=false;
                        for(Mask q=join&~req[row];q;q&=q-1){
                            int a=__builtin_ctz(q);
                            if(pat->masks[a]&bit){
                                auto &c=packets[a];
                                if(p.n+c.n>=opt.n){skip=true;break;}
                                for(int i=0;i<c.n;i++)p.list[p.n++]=c.list[i];
                            }
                        }
                        if(!skip){assert(p.n>=2);opt=p;}
                        if(opt.n==2)break;
                    }
                }
            }
            if(before==log.size())break;
        }
        if(opt.n==12)return 1;
        size_t save=log.size();
        for(int j=0;j<opt.n;j++){
            take(opt.list[j]);
            int r=search();if(r)return r;
            undo(save);
        }
        return 0;
    }
    int test(const Grid&g,const Pattern&A,int n){
        grid=&g;pat=&A;budget=n;log.clear();used.assign(g.npos,0);req.assign(g.inc.size(),0);alive.assign(g.moves.size(),1);
        return search();
    }
};
#ifndef NO_FILTER_MAIN
int main(int argc,char**argv){
    init();int n=argc>1?atoi(argv[1]):25;
    map<Shape,Pattern> all;
    Filter s;array<int,3> tally{};
    Shape A;X u,w;int j,a,c=0;
    Grid G;Off last{};
    while(cin>>A[0]>>A[1]>>A[2]>>j>>a){
        for(int &z:u)cin>>z;for(int &z:w)cin>>z;
        X key{j,a,0,0};if(last!=Off{key,u,w}){
            DoubleCone cone;cone.make(j,a,u,w);cone.build(G,1);last=Off{key,u,w};
        }
        int b=s.test(G,all.try_emplace(A,A).first->second,n);
        tally[b]++;
        if(b){
            for(auto t:A)cout<<t<<" ";cout<<j<<" "<<a;for(int z:u)cout<<" "<<z;for(int z:w)cout<<" "<<z;cout<<"\n";
        }
        if(++c%3000==0)cerr<<c<<" solved "<<tally[0]<<" feasible "<<tally[1]<<" unknown "<<tally[2]<<" t "<<double(clock())/CLOCKS_PER_SEC<<"\n";
    }
    cerr<<c<<" solved "<<tally[0]<<" feasible "<<tally[1]<<" unknown "<<tally[2]<<" t "<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
#endif
