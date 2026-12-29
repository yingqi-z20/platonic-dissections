// Move vacant positions towards the interior. A terminal may be any matched
// position on the same side in the specified region, not a new physical edge.
#define FAMILY_LIBRARY
#include "independent.cpp"
struct Ports:Family{
    vector<unsigned char> region;
    vector<int> dist;
    void init(int small,int sum){
        dist.resize(M*11);region.assign(M,0);
        for(int u=0;u<M;u++){
            auto x=point(u);
            region[u]=lo(x)>=small&&rad(x)>=sum;
        }
    }
    bool port(int a){return region[a/11];}
    int un(int s){
        int n=0;for(int a:holes[s])n+=!port(a);
        return n;
    }
    // A directed move from an unmatched slot a through b to its old match.
    // Layer by reverse BFS from eligible matched terminals.
    int layers(int s){
        vector<int> Q;fill(dist.begin(),dist.end(),-1);
        for(int u=0;u<M;u++)if(region[u]&&V[u].type==s)
            for(int a=11*u+3*s;a<11*u+(s?11:3);a++)if(mate[a]>=0){
                dist[a]=0;Q.push_back(a);
            }
        int n=0,far=0;
        for(size_t i=0;i<Q.size();i++){
            int p=Q[i],b=mate[p];
            for(int j=0;j<deg(b);j++){
                int a=neighbor(b,j);if(a<0||mate[a]==OFF||dist[a]>=0)continue;
                dist[a]=dist[p]+1;
                if(freep(a)){
                    if(!port(a)){n++;far=max(far,dist[a]);}
                }else Q.push_back(a);
            }
        }
        cerr<<"layer "<<s<<" reachable "<<Q.size()<<" open "<<n<<" far "<<far<<"\n";
        return n;
    }
    bool dfs(int p,int d){
        if(!d){
            assert(!freep(p));set(p,-2);dist[p]=-1;return true;
        }
        dist[p]=-1;
        for(int j=0;j<deg(p);j++){
            int b=neighbor(p,j);if(b<0||mate[b]<0)continue;
            int v=mate[b];if(dist[v]!=d-1)continue;
            if(dfs(v,d-1)){
                set(p,b);set(b,p);return true;
            }
        }
        return false;
    }
    void drain(int s){
        cerr<<"side "<<s<<" before "<<un(s)<<" of "<<count(s)<<"\n";
        while(un(s)&&layers(s)){
            vector<int> start=holes[s];
            int n=0;
            for(int a:start)if(!port(a)&&dist[a]>0){
                if(dfs(a,dist[a]))n++;
                commit();
            }
            assert(n);cerr<<"moved "<<n<<" left "<<un(s)<<"\n";
        }
        int depths[50]={},mins[50]={},sizes[12]={};
        for(int p:holes[s])if(!port(p)){
            auto x=point(p/11);depths[rad(x)/10]++;mins[min(49,lo(x))]++;
            int n=reach(p,128,false);
            int j=0;while((1<<j)<n)j++;sizes[j]++;
        }
        cerr<<"side "<<s<<" pending "<<un(s)<<" sizes";
        for(auto n:sizes)cerr<<" "<<n;
        cerr<<"\nR/10:";
        for(int i=0;i<33;i++)if(depths[i])cerr<<" "<<i<<":"<<depths[i];
        cerr<<"\nmin:";
        for(int i=0;i<50;i++)if(mins[i])cerr<<" "<<i<<":"<<mins[i];
        cerr<<"\n";
    }
};
#ifndef PORTS_LIBRARY
int main(int argc,char**argv){
    assert(argc>=5);ios::sync_with_stdio(false);cin.tie(nullptr);
    Ports p;p.build(stoi(argv[1]),argv[2]);
    if(argc>6)p.protect(21,5);
    int w=stoi(argv[3]),r=stoi(argv[4]);
    p.init(w<0?108:w,r);
    p.global(50);p.drain(0);if(w<0)p.init(-w,r);p.drain(1);
    if(argc>5)p.saveC(argv[5]);
}
#endif
