// In the first stage B vacancies at checked sockets can be left unattended.
// Exchanges with these slots preserve the true matching in the cube.
#define TIP_LIBRARY
#include "take.cpp"
struct PortSearch:Outlets{
#ifdef WATCH_PORTS
#include "price.hpp"
#endif
    int goal=0;double weight=0,charge=0;
    void resolve(int p){
        if(socket[p]){rate(p,false);return;}
        int n=reach(p,cap,true);
        if(!n||!side(p))return;
        for(int i=1;i<n;i++)if(socket[que[i]]){
            int a=que[i];int b=mate[a];assert(b>=0);set(a,-2);
            for(int j=par[i];j>=0;j=par[j]){
                int u=que[j];int z=mate[u];set(u,b);set(b,u);b=z;
            }
            return;
        }
#ifdef WATCH_PORTS
        if(n>cap&&isLocked(n))rate(p,true);
#endif
    }
    void pivot(int u){
        int k=V[u].type;V[u].type^=1;
        int t=0,s[11];
        for(int p=u*11;p<u*11+11;p++){
            if(side(p)==k){
                int b=mate[p];if(b>=0){set(b,-2);s[t++]=b;}
                set(p,OFF);
            }else{set(p,-2);s[t++]=p;}
        }
        if(!t)return;
        int v=rnd(t);
        for(int j=0;j<t;j++){
            int p=s[(v+j)%t];if(freep(p))resolve(p);
        }
    }
    void refreshFree(){
        commit();for(auto &s:hard)while(!s.empty())changeH(s.back(),false);
        for(int k:{0,1})for(int i=count(k)-1;i>=0;i--){resolve(holes[k][i]);commit();}
    }
    double price(){
        int delta=count(1)-count(0)+h(0)-h(1);
#ifdef WATCH_PORTS
        return hc()+weight*abs(delta-goal)/11.+.10*(total()-inports)+charge*count(0);
#else
        return hc()+weight*abs(delta-goal)/11.+charge*count(0);
#endif
    }
    bool sweep(double temp){
        int k=hc()&&rnd(13)?(rnd(hc())>=h(0)):(count(1)-count(0)>goal);
        if(!count(k))k^=1;
        int u=selectone(k,rnd(4)?tabu:-1);
        if(u<0)return false;
        double before=price();
        int n=0,num=1+rnd(rnd(5)?3:13),changes[16];
        while(n<num){
            if(u<0||find(changes,changes+n,u)!=changes+n)break;
            int hst=logH.size();
            changes[n++]=u;pivot(u);
            double d=price()-before;
            if(n==num||d>4.1||d<-.55||(!(n&1)&&rnd(3)))break;
            k^=1;u=selectone(k,u,rnd(5)?fresh(k,hst):-1);
        }
        double d=price()-before;
        if(d>0&&rnd.uniform()>exp(-d/temp)){
            undo();for(int i=0;i<n;i++)V[changes[i]].type^=1;return false;
        }
        commit();tabu=changes[0];return true;
    }
    void run(string prefix,int duration,double temp,int horizon,int target,double w,double slope){
        double start=sec(),next=0,check=-1,show=0,low=1e20;
        int done=0,attempts=0,best=1<<30;
        cap=horizon;goal=target;weight=w;charge=slope;
        refreshFree();
        for(int wave=0;;wave++){
            double now=sec()-start;
            if(now>=check||now>=duration||!hc()){
                gather();
#ifdef WATCH_PORTS
                markLocked();
                assert(left()==count(1)-inports);
#endif
                refreshFree();now=sec()-start;
                int debt=count(0)+left();
                cerr<<"check "<<now<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)
                    <<" routed "<<count(1)-left()<<" debt "<<debt<<" energy "<<price()<<endl;
                if(debt<best){best=debt;output(prefix+".best");}
                if(!debt){output(prefix+".sol");break;}
                if(price()<low){low=price();output(prefix+".low");}
                if(now>=duration)break;
#ifdef WATCH_PORTS
                check=now+20;
#else
                check=now+46;
#endif
            }
            if(now>=show){
                cerr<<"time "<<now<<" it "<<attempts<<" accept "<<done<<" free "<<count(0)<<" "<<count(1)
                    <<" hard "<<h(0)<<" "<<h(1)<<" debt "<<count(0)+left()<<" energy "<<price()<<endl;
                show=now+8;
                if(price()<low){low=price();output(prefix+".low");}
            }
            for(int j=0;j<9600;j++){
                attempts++;done+=sweep(temp*(1.18-.36*j/9600.));
                if(j%1200==1199)refreshFree();
                if(!total())break;
            }
        }
        output(prefix+".last");
    }
};
int main(int argc,char**argv){
    assert(argc==11);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    PortSearch t;t.build(stoi(argv[1]),argv[2]);
    t.readPorts(argv[3],stoi(argv[1]));rnd.x=stoull(argv[6]);
    t.run(argv[4],stoi(argv[5]),stod(argv[7]),stoi(argv[8]),stoi(argv[9]),stod(argv[10]),.019);
}
