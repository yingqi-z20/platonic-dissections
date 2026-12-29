// Try to repair relatively small sets of Hall defects with unrestricted rechecks.
#define TETRA
#include "../flex.cpp"
struct Mend:Flex{
    double begin=0;
    double elapsed(){return double(clock())/CLOCKS_PER_SEC-begin;}
    int best=10000000;
    void global(int limit,int id){
        commit();
        for(auto &j:hard)while(j.size())j.del(j.a.back());
        repair();
        cap=limit; recheck(false);
        cerr<<"batch "<<id<<" t "<<elapsed()<<" exact "<<count(0)<<" "<<count(1)
            <<" small "<<h(0)<<" "<<h(1)<<" horizon "<<cap<<endl;
        if(score()<best){
            best=score();save(prefix+".best");
            if(!best)save(prefix+".sol");
        }
    }
    int roll(int a){return a>1?rnd(a):0;}
    int selectone(int k,int avoid,int req=-1){
        if(!count(k))return -1;
        int t=req>=0?req:(h(k)&&rnd(10)?hard[k].sample():holes[k].sample());
        int size=reach(t,false),u=-1,touched=0;
        int R=1+roll(min(size,rnd(3)?8:64));
        for(int j=0;j<R;j++){
            int p=(j==0?t:q[roll(min(size,cap))]);
            auto put=[&](int v){
                if(v!=avoid&&V[v].type==k&&V[v].fixed<0&&!rnd(++touched))u=v;
            };
            put(p/11);
            for(int z=0;z<adj[p].n;z++){
                int b=adj[p].dst[z];if(mate[b]==OFF)put(b/11);
            }
        }
        return u;
    }
    double eval(double penalty,double regular){
        return h(0)+h(1)+penalty*abs(count(1)-count(0)+h(0)-h(1))/11.+regular*score();
    }
    int step(int prev,double temp,double penalty,double regular){
        int a=h(0)+h(1);
        int k=a&&rnd(12)?(rnd(a)>=h(0)):(count(0)<count(1));
        if(!count(k))k^=1;
        int u=selectone(k,rnd(4)?prev:-1);
        if(u<0)return prev;
        double before=eval(penalty,regular);
        int flips[14],n=0,m=1+rnd(rnd(5)?3:11);
        while(n<m){
            if(u<0||find(flips,flips+n,u)!=flips+n)break;
            int start=loghard.size();
            flips[n++]=u;
            move(u);V[u].type^=1;
            double d=eval(penalty,regular)-before;
            if(n==m||d>4.1||d<-.5||(!(n&1)&&rnd(3)))break;
            k^=1;
            int hit=-1,w=0;
            for(int j=start;j<(int)loghard.size();j++){
                int p=loghard[j].first;
                if(mate[p]==FREE&&side(p)==k&&!rnd(++w))hit=p;
            }
            u=selectone(k,u,rnd(5)?hit:-1);
        }
        double diff=eval(penalty,regular)-before;
        if(diff>0&&rnd.uniform()>exp(-diff/temp)){
            undo();for(int i=0;i<n;i++)V[flips[i]].type^=1;return prev;
        }
        commit();return flips[0];
    }
    void go(double sec,double heat,double pen,double reg,int radius,int iters){
        for(auto&s:hard)s.init(mate.size());
        begin=double(clock())/CLOCKS_PER_SEC;
        int prev=-1;
        for(int r=0;;r++){
            global(radius,r);
            if(!score()||elapsed()>=sec)break;
            double cur=eval(pen,reg);
            for(int i=1;score()&&i<=iters;i++){
                prev=step(prev,heat*(1.17-.34*i/iters),pen,reg);
                if(!(i%192))recheck(false);
                double m=eval(pen,reg);
                if(m<cur-.2)cur=m;
                if(!(i%512)&&elapsed()>=sec)break;
                if(!h(0)&&!h(1)&&!balance())break;
                if(score()>best+140&&h(0)+h(1)<10)break;
            }
        }
        save(prefix+".last");
    }
};
int main(int argc,char**argv){
    assert(argc>=5);Mend t;t.read(argv[1],argv[2]);t.prefix=argv[3];
    rnd.x=argc>5?stoull(argv[5]):3005;
    t.go(stod(argv[4]),argc>6?stod(argv[6]):.21,argc>7?stod(argv[7]):.47,argc>8?stod(argv[8]):.014,
        argc>9?stoi(argv[9]):197,argc>10?stoi(argv[10]):15000);
}
