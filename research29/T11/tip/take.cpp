// Check the maximum number of vacant B slots that can be routed to distinct
// designated outlets in an otherwise fixed maximum matching.
#define CUBE_LIBRARY
#include "../cube.cpp"
struct Outlets: Cube{
#include "rematch.hpp"
#ifndef WATCH_PORTS
    vector<char> socket;
#endif
    void readPorts(const string&file,int label){
        int h,w,n,t;ifstream in(file);in>>h>>w>>n>>t;
        assert(in&&h==label&&w==K);
        while(n--){
            int a,b,c;in>>a>>b>>c;
            for(int j=0;j<2*c;j++){int g;in>>g;}
        }
        socket.assign(11*M,0);int good=0,hit=0,fx=0;
        while(t--){
            X x;int b,i;
            in>>x[0]>>x[1]>>x[2]>>b>>i;
            assert(in&&::id(x)>=0&&b>=3&&b<11);
            int p=11*::id(x)+b;assert(!socket[p]);
            socket[p]=1;good+=mate[p]!=OFF;hit+=freep(p);fx+=V[p/11].fixed>=0;
        }
#ifdef WATCH_PORTS
        inports=hit;
#endif
        cerr<<"active outlets "<<good<<" free "<<hit<<" fixed "<<fx<<endl;
    }
    int left(){
        int u=0;for(int p:holes[1])if(!socket[p])u++;
        return u;
    }
    bool escape(int p,int bad,int limit){
        assert(freep(p)&&side(p)&&!socket[p]);
        rolltag();int n=1;que[0]=p;tag[p]=stamp;par[0]=-1;
        for(int i=0;i<n&&i<limit;i++){
            int a=que[i];
            for(int j=0;j<3;j++){
                int b=neighbor(a,j);if(b<0)continue;
                int c=mate[b];
                if(c<0||tag[c]==stamp||tag[c]==bad)continue;
                if(socket[c]){
                    delfree(p);addfree(c);
                    for(int k=i;k>=0;k=par[k]){
                        int q=que[k],z=mate[q];mate[b]=q;mate[q]=b;b=z;
                    }
                    return true;
                }
                que[n]=c;par[n++]=i;tag[c]=stamp;
            }
        }
        if(n<=limit)for(int i=0;i<n;i++)tag[que[i]]=bad;
        return false;
    }
#include "collect.hpp"
    void transfer(){
        commit();
        for(auto &s:hard)while(!s.empty())changeH(s.back(),false);
        for(int lim:{40,600,10000,INF}){
            rolltag();int bad=stamp;
            for(int i=count(1)-1;i>=0;i--){
                int p=holes[1][i];if(!socket[p])escape(p,bad,lim);
            }
            cerr<<"outlets lim "<<lim<<" left A "<<count(0)<<" B "<<left()<<" moved "<<count(1)-left()<<" t "<<sec()<<endl;
        }
        sizes();
    }
    void sizes(){
        for(int k=0;k<2;k++){
            int c[7]={};
            for(auto p:holes[k])if(!socket[p]){
                int a=reach(p,2000,false);c[a==1?0:a<=10?1:a<=50?2:a<=200?3:a<=1000?4:a<=2000?5:6]++;
            }
            cerr<<"sizes "<<k;for(int x:c)cerr<<" "<<x;cerr<<endl;
        }
    }
};
#ifndef TIP_LIBRARY
int main(int argc,char**argv){
    assert(argc>=4);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Outlets t;t.build(stoi(argv[1]),argv[2]);t.cap=120;t.repair();
    t.readPorts(argv[3],stoi(argv[1]));
#ifdef WAVE
    t.gather();t.sizes();
#else
    t.transfer();
#endif
    if(argc>4)t.output(argv[4]);
}
#endif
