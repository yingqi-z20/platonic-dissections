#define TETRA
#include "../flex.cpp"
#include <map>
struct Tree:Flex{
    vector<int> dom;
    int sideID[2];
    void run(){
        repair();
        dom.assign(mate.size(),-1);
        for(int s=0;s<2;s++){
            map<int,int>sizes;
            int tail=0,m=0;
            for(auto p:holes[s].a)q[tail++]=p;
            for(int i=0;i<tail;i++){
                int p=q[i];dom[p]=s;
                if(mate[p]>=0)dom[mate[p]]=s;
                for(int j=0;j<adj[p].n;j++){
                    int y=mate[adj[p].dst[j]];
                    assert(y!=FREE);
                    if(y>=0&&dom[y]<0){dom[y]=s;q[tail++]=y;}
                }
            }
            cerr<<"side "<<s<<" holes "<<count(s)<<" reach "<<tail<<endl;
            vector<int> lengths;
            cap=20000;
            for(auto p:holes[s].a)lengths.push_back(reach(p,false));
            sort(lengths.begin(),lengths.end());
            cerr<<"sizes:";for(int a:lengths)cerr<<" "<<a;cerr<<endl;
        }
        for(int i=0;i<2;i++){
            map<array<int,2>,array<int,3>> stats;
            for(int p=0;p<mate.size();p++)if(dom[p]==i&&side(p)==i){
                auto &v=V[p/11];auto &r=stats[{v.x[0]/10,v.x[1]/10}];
                r[0]++;r[1]+=mate[p]==FREE;
            }
            cerr<<"region "<<i<<endl;
            for(int x=0;x*10<=V.back().x[0];x++){
                for(int y=0;y*10<=V.back().x[1];y++){
                    auto &r=stats[{x,y}];char b[20];snprintf(b,20,"%5d",r[0]);cerr<<b;
                }
                cerr<<"\n";
            }
        }
    }
};
int main(int argc,char **argv){
    Tree t;t.read(argv[1],argv[2]);t.run();
}
