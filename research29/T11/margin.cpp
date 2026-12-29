// Assign site prices from the deficient shores of the residual matching.
#define PRESSURE_LIBRARY
#include "pressure.cpp"
struct Marginal:Pressure{
    vector<float> prices;
    vector<int> level;
    double delta;
    int rounds;
    void price(){
        // For each position, count it in a deficient side whenever it is
        // exposed or can be moved to a deficit through alternating arcs.
        prices.assign(M,0);
        level.assign(11*M,0);
        vector<int> q=holes[1];
        for(int p:q)level[p]=1;
        for(int i=0;i<(int)q.size();i++){
            int p=q[i];
            int h=level[p],u=p/11;
            for(int j=0;j<deg(p);j++){
                int b=neighbor(p,j);if(b<0||level[b])continue;
                level[b]=h;
                int a=mate[b];
                if(a>=0&&!level[a]){level[a]=h+1;q.push_back(a);}
            }
        }
        size_t reachB=q.size();
        for(int u=0;u<M;u++)if(V[u].fixed==-1){
            float w=0;
            for(int p=11*u;p<11*u+11;p++){
                int d=level[p];
                if(!d&&side(p)==1&&!V[u].type){
                    // A newly enabled B slot inside the same deficient
                    // component cannot be paid from outside that component.
                    int m=1;
                    for(int j=0;j<3;j++){
                        int b=neighbor(p,j);if(b<0)continue;
                        if(!level[b]){m=0;break;}
                        m=max(m,level[b]+1);
                    }
                    d=m;
                }
                if(d)w+=1.f+2.5f/(.5f+.15f*d);
            }
            prices[u]=.09f+w/11;
        }
        cerr<<"affected B slots "<<reachB<<"\n";
    }
    double base(){return hc()+limiter*(count(1)-h(1));}
    bool walkM(double heat){
        if(!total())return false;
        int k=rnd(hc()+3)>=h(0);
        if(!count(k))k=1-k;
        int root=h(k)?hard[k][rnd(h(k))]:holes[k][rnd(count(k))];
        if(k&&rnd(9)==0)root=holes[k][rnd(count(k))];
        int u=pick(k,tabu,rnd(4)?6:27,root);
        if(u<0)return false;
        double e0=base(),changeprice=0;
        int path[32],n=0;
        int limit=1+rnd(3)+(rnd(2)?0:rnd(22));
        while(n<limit&&u>=0){
            int from=logH.size();
            changeprice+=(V[u].type?-1:1)*prices[u];
            path[n++]=u;change(u);
            double gap=base()+weight*changeprice-e0;
            if(gap<0||(gap==0&&rnd(2))||gap>5||n==limit)break;
            k=V[u].type;
            int a=fresh(k,from);
            if(a<0&&rnd(2))a=fresh(k^=1,from);
            if(a<0&&rnd(2))break;
            u=pick(k,u,12,a);
            if(find(path,path+n,u)!=path+n)break;
        }
        double d=base()+weight*changeprice-e0;
        if(d>0&&rnd.uniform()>exp(-d/heat)){
            undo();for(int i=0;i<n;i++)V[path[i]].type^=1;return false;
        }
        commit();tabu=path[0];delta+=changeprice;return true;
    }
    void runM(string name,int duration,double temp,double w,double l,int lim){
        cap=lim;weight=w;limiter=l;
        double t0=sec(),next=0,best=1e30,check=0;long long iter=0,good=0;
        for(rounds=0;;rounds++){
            global(10);
            double t=sec()-t0;
            double quality=count(1)+17*hc();
            cerr<<"round "<<rounds<<" t "<<t<<" iter "<<iter<<" good "<<good<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" cost "<<quality<<" best "<<best<<"\n";
            if(quality<best){dump(name+".best");status(name,3000);best=quality;}
            if(t>=duration||(!count(1)&&!hc()))break;
            price();delta=0;
            double heat=temp*(rounds%6==4?1.12:rounds%6==5?.88:1.);
            for(int i=0;i<48&&total()&&sec()-t0<duration;i++){
                for(int j=0;j<8192&&total();j++,iter++)good+=walkM(heat);
                refresh(cap);
                if(sec()-t0>=next){
                    cerr<<"t "<<sec()-t0<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" net "<<delta<<"\n";
                    next=sec()-t0+6;
                }
            }
        }
        dump(name+".last");status(name+".last",3000);
    }
};
int main(int argc,char**argv){
    if(argc<12)return 2;
    rnd.x=atoi(argv[11]);Marginal s;
    s.load(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),argv[4]);
    s.runM(argv[5],atoi(argv[6]),atof(argv[7]),atof(argv[8]),atof(argv[9]),atoi(argv[10]));
}
