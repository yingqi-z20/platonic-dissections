#define TETRA_LIBRARY
#include "tetra.cpp"
#include "triples.hpp"
int main(int argc,char **argv){
    Tetra g;int n=atoi(argv[1]),phase=atoi(argv[2]);rnd.x=344;
    g.generate(n,phase,120,argc>5?argv[5]:"");
    for(auto &s:g.hard)s.init(g.mate.size());
    g.cap=atoi(argv[3]);g.recheck(true);
    auto v=candidates(g,phase);
    for(int i=int(v.size())-1;i>0;i--)swap(v[i],v[rnd(i+1)]);
    int tries=0,accept=0;
    auto h=[&](){return g.h(0)+g.h(1);};
    int h0=h();vector<int>hist(35);
    vector<int>ht(15);
    for(auto [z,a,b]:v){
        if(g.V[z].type!=0||g.V[a].type!=1||g.V[b].type!=1)continue;
        int score=h();
        g.move(z);g.move(a);g.move(b);
        int de=h()-score;
        if(de>=0)hist[de]++;
        tries++;
        if(de<=0){
            g.V[z].type=1;g.V[a].type=g.V[b].type=0;
            g.commit();accept++;ht[min(g.V[z].x[1],g.V[z].x[2])]++;
        }else g.undo();
    }
    cerr<<"cap "<<g.cap<<" candidates "<<v.size()<<" tries "<<tries<<" accept "<<accept<<" hard "<<h0<<" -> "<<h()<<"\n";
    for(int x:hist)cerr<<x<<" ";cerr<<"\n";
    for(int x:ht)cerr<<x<<" ";cerr<<"\n";
    g.recheck(true);cerr<<"actual "<<g.count(0)<<" "<<g.count(1)<<" hard "<<g.h(0)<<" "<<g.h(1)<<" diff "<<g.balance()<<"\n";
    g.save(argv[4]);
}
