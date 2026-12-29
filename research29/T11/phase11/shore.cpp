// Seeded contact graph for local SAT. Vertices outside the free region
// retain their type. Contract their old pairs, stopping at large alternating trees.
#define TETRA
#define PREFILL
#include "../flex.cpp"
#include <queue>
struct Shore: Flex {
    vector<signed char> open;
    vector<char> internal;
    vector<int> dist;
    void zone(int h,int r,int seed=-1){
        cap=h;dist.assign(V.size(),-1);internal.assign(V.size(),0);
        open.assign(mate.size(),-1);
        queue<int> Q;
        auto push=[&](int u,int d){
            if(dist[u]<0){dist[u]=d;Q.push(u);}
        };
        if(seed==-1){
            for(int k=0;k<2;k++)for(int p:holes[k].a){
                int n=reach(p,false);
                if(n>cap)continue;
                for(int i=0;i<n;i++)push(q[i]/11,0);
            }
        }else push(seed,0);
        int count=0;
        while(!Q.empty()){
            int u=Q.front();Q.pop();
            if(V[u].fixed<0)internal[u]=1,count++;
            if(dist[u]==r)continue;
            for(int p=u*11;p<u*11+11;p++){
                for(int j=0;j<adj[p].n;j++)push(adj[p].dst[j]/11,dist[u]+1);
            }
        }
        cerr<<"local flexible sites "<<count<<endl;
    }
    bool canRelease(int p){
        if(internal[p/11])return false;
        if(open[p]>=0)return open[p];
        int n=1;q[0]=p;seen[p]=++nr;
        for(int i=0;i<n;i++){
            int a=q[i];
            for(int j=0;j<adj[a].n;j++){
                int b=adj[a].dst[j],v=mate[b];
                if(v>=0 && !internal[v/11]&&!internal[b/11] && seen[v]!=nr){
                    seen[v]=nr;q[n++]=v;
                    if(n>cap){open[p]=1;return true;}
                }
            }
        }
        open[p]=0;return false;
    }
    void build(const string &dst){
        ofstream out(dst);
        vector<char> used(mate.size(),0);
        queue<int> Q;
        auto put=[&](int p){
            if(!used[p])Q.push(p),used[p]=1;
        };
        for(int u=0;u<(int)V.size();u++)if(internal[u]){
            for(int a=0;a<11;a++){
                int p=11*u+a;put(p);
                if(mate[p]>=0)put(mate[p]);
            }
        }
        for(int k=0;k<2;k++)for(int p:holes[k].a)put(p);
        int total=0,ne=0;
        while(!Q.empty()){
            int p=Q.front();Q.pop();total++;
            bool in=internal[p/11],soft=canRelease(p);
            out<<p<<" "<<V[p/11].type<<" "<<dist[p/11]<<" "<<in<<" "<<soft<<" "<<mate[p];
            if(!soft)for(int j=0;j<adj[p].n;j++){
                int b=adj[p].dst[j];
                if(!internal[b/11]&&mate[b]==OFF)continue;
                if(b==mate[p]&&!in&&!internal[b/11])continue;
                out<<" "<<b;ne++;
                if(!internal[b/11]&&mate[b]>=0&&!internal[mate[b]/11]){
                    if(!canRelease(mate[b]))put(mate[b]);
                }else put(b);
            }
            out<<"\n";
        }
        cerr<<"rows "<<total<<" incidences "<<ne<<endl;
    }
};
int main(int argc,char**argv){
    assert(argc>=6);
    Shore t;t.read(argv[1],argv[2]);t.repair();
    cerr<<t.count(0)<<" "<<t.count(1)<<endl;
    t.zone(stoi(argv[4]),stoi(argv[5]),argc>6?stoi(argv[6]):-1);
    t.build(argv[3]);
}
