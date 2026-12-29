// Keep recently witnessed Hall obstructions as additional temporary penalties.
#define PRESSURE_LIBRARY
#include "pressure.cpp"
#include <deque>
struct Breakout:Pressure{
    struct Cut{vector<int> var;int side,gain;};
    vector<vector<int>> incident;
    vector<Cut> cuts;
    deque<int> active;vector<int> vacant;
    long long bad=0;double pen=.04;
    void learn(int p,int lim){
        int k=side(p),n=reach(p,lim,false);if(n>lim)return;
        vector<int> c;
        auto insert=[&](int u){
            if(V[u].fixed<0&&V[u].type==k)c.push_back(u);
        };
        for(int i=0;i<n;i++){
            int a=que[i];insert(a/11);
            for(int j=0;j<deg(a);j++){
                int b=neighbor(a,j);if(b<0)continue;
                if(freep(b))return;
                if(mate[b]==OFF)insert(b/11);
            }
        }
        sort(c.begin(),c.end());c.erase(unique(c.begin(),c.end()),c.end());
        if(c.empty()||c.size()>55)return;
        int id;
        if(vacant.empty()){id=cuts.size();cuts.emplace_back();}
        else{id=vacant.back();vacant.pop_back();}
        cuts[id]={move(c),k,0};
        active.push_back(id);
        for(int u:cuts[id].var)incident[u].push_back(id);
        bad++;
    }
    void reduce(int maxsize){
        while(active.size()>size_t(maxsize)){
            int id=active.front();active.pop_front();
            auto&e=cuts[id];bad-=!e.gain;
            for(int u:e.var){auto&a=incident[u];auto j=find(a.begin(),a.end(),id);assert(j!=a.end());*j=a.back();a.pop_back();}
            vacant.push_back(id);
        }
    }
    void update(int u){
        int k=V[u].type;
        for(int id:incident[u]){
            auto&c=cuts[id];
            bad-=!c.gain;
            c.gain+=(k==c.side?1:-1);assert(c.gain>=0&&c.gain<=(int)c.var.size());
            bad+=!c.gain;
        }
    }
    double val(){return E()+pen*bad;}
    int choose(int k){
        auto&s=h(k)?hard[k]:holes[k];
        if(!h(k)||!rnd(5))return s[rnd(s.size())];
        int p=s[rnd(s.size())],score=-1;
        for(int j=0;j<4;j++){
            int q=s[rnd(s.size())],z=incident[q/11].size();
            if(z>score){p=q;score=z;}
        }
        return p;
    }
    bool stepB(double heat){
        int k=rnd(hc()+2)>=h(0);if(!count(k))k=1-k;
        int p=choose(k);if(k&&rnd(15)==0)p=holes[k][rnd(count(k))];
        int u=pick(k,tabu,rnd(4)?8:24,p);
        if(u<0)return false;
        double e0=val();
        int path[32],n=0,lim=1+rnd(3)+(rnd(2)?0:rnd(22));
        while(n<lim&&u>=0){
            int from=logH.size();
            path[n++]=u;update(u);change(u);
            double d=val()-e0;
            if(d<0||(d==0&&rnd(3))||n==lim||d>5.1)break;
            k=V[u].type;
            p=fresh(k,from);
            if(p<0&&rnd(2))p=fresh(k^=1,from);
            if(p<0&&rnd(2))break;
            u=pick(k,u,10,p);
            if(find(path,path+n,u)!=path+n)break;
        }
        double d=val()-e0;
        if(d>0&&rnd.uniform()>exp(-d/heat)){
            undo();for(int i=n-1;i>=0;i--){int u=path[i];update(u);V[u].type^=1;}
            return false;
        }
        commit();tabu=path[0];return true;
    }
    void run(string dst,int duration,int lim,double heat,double w,double l,double q,int memory){
        cap=lim;weight=w;limiter=l;pen=q;
        double t0=sec(),next=0,best=1e40,rem=45,store=0;
        long long it=0,ok=0;
        incident.resize(M);
        global(10);
        for(;;){
            double t=sec()-t0;
            if(t>=next||t>=duration||!hc()){
                cerr<<"t "<<t<<" iter "<<it<<" good "<<ok<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" weight "<<pen*bad<<" score "<<E()<<" best "<<best<<"\n";next=t+6;
            }
            if(E()<best&&t>=store){dump(dst+".best");status(dst,2000);best=E();store=t+2;}
            if(t>=duration||(!hc()&&!count(1)))break;
            for(int a=0;a<4096&&total();a++,it++)ok+=stepB(heat);
            refresh(cap);
            for(int k=0;k<2;k++)for(int p:hard[k])learn(p,min(22,cap));
            reduce(memory);
            if(t>=rem||!hc()){global(8);rem=t+45;}
        }
        global(11);dump(dst+".last");status(dst+".last",5000);
        reduce(0);assert(!bad);
    }
};
int main(int argc,char**argv){
    if(argc<14)return 2;
    rnd.x=atoi(argv[11]);Breakout s;
    s.load(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),argv[4]);
    s.run(argv[5],atoi(argv[6]),atoi(argv[10]),atof(argv[7]),atof(argv[8]),atof(argv[9]),atof(argv[12]),atoi(argv[13]));
}
