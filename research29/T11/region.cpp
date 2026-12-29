#define main unused_old_main
#include "tighten.cpp"
#undef main
#include <map>
int main(int argc,char **argv){
    Fixed f(stoi(argv[1]),argv[2]);int n=f.n;
    vector<int> dist(f.B.size(),-1),q=f.unmatched;
    for(int b:q)dist[b]=0;
    int far=0;
    int hist[4][100]={},range[100]={};
    for(int i=0;i<int(q.size());++i){
        int b=q[i];auto &x=f.site[f.blist[b/8]];
        int v=max_element(x.begin(),x.end())-x.begin();
        int d=n-x[v];hist[v][d/10]++;range[dist[b]/10<100?dist[b]/10:99]++;
        for(int a:f.adj[b])if(a>=0){
            int y=f.A[a];assert(y>=0);
            if(dist[y]==-1){dist[y]=dist[b]+1;far=max(far,dist[y]);q.push_back(y);}
        }
    }
    cerr<<"reachable "<<q.size()<<" of "<<f.B.size()<<" far "<<far<<"\n";
    for(int i=0;i<4;i++){for(int j=0;j<=n/10;j++)if(hist[i][j])cerr<<j*10<<"="<<hist[i][j]<<" ";cerr<<"\n";}
    for(int j=0;j<100;j++)if(range[j])cerr<<j*10<<"="<<range[j]<<" ";cerr<<"\n";
}
