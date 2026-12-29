#define main flex_main
#include "flex.cpp"
#undef main
#include <map>
struct Test:Flex {
 void prices(int k,int lim){
    for(auto &s:hard)s.init(mate.size());
    cap=lim;
    recheck(true);int hh=h(0)+h(1);
    map<pair<int,int>,int> tab,all;
    for(int i=0;i<int(V.size());i++){
        Site &v=V[i];if(v.fixed!=-1||v.type!=k)continue;
        move(i);int cost=h(0)+h(1)-hh;
        if(cost<=0)cout<<i<<" : "<<v.x[0]<<' '<<v.x[1]<<' '<<v.x[2]<<' '<<cost<<'\n';
        tab[make_pair(min(v.x[0],v.x[1]),cost)]++;
        undo();
    }
    for(auto [key,count]:tab)if(key.second<2)cerr<<key.first<<" cost "<<key.second<<": "<<count<<"\n";
 }
};
int main(int argc,char**argv){
  Test t;t.read(argv[1],argc>4?argv[4]:"");t.prices(atoi(argv[2]),atoi(argv[3]));
}
