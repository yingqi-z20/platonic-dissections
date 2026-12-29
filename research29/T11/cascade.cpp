// Match by short augmentations and propagate toward slots with no remaining choices.
#define PRESSURE_LIBRARY
#include "pressure.cpp"
struct Cascade:Pressure{
    static constexpr int DEPTH=36;
    vector<unsigned char> degs;
    int path[DEPTH],length;
    int mode;
    void start(){
        degs.assign(11*M,0);
        for(int u=0;u<M;u++)for(int p=11*u;p<11*u+11;p++){
            int k=side(p);
            for(int i=0;i<deg(p);i++){
                int b=neighbor(p,i);if(b>=0&&V[b/11].type!=k)degs[p]++;
            }
        }
    }
    void colors(int u){
        int k=V[u].type;
        for(int p=11*u;p<11*u+11;p++){
            for(int i=0;i<deg(p);i++){
                int b=neighbor(p,i);if(b<0)continue;
                degs[b]+=(side(p)==k?-1:1);
            }
        }
    }
    int cost(int u){
        // Approximate the number of newly isolated slots.
        int n=0,k=V[u].type;
        for(int p=11*u;p<11*u+11;p++){
            if(side(p)==k){
                n-=!degs[p];
                for(int i=0;i<deg(p);i++){
                    int b=neighbor(p,i);
                    if(b>=0&&degs[b]==1&&V[b/11].type!=k)n++;
                }
            }else{
                n+=!degs[p];
                for(int i=0;i<deg(p);i++){
                    int b=neighbor(p,i);
                    if(b>=0&&!degs[b]&&V[b/11].type==k)n--;
                }
            }
        }
        return n;
    }
    bool seen(int u){
        return find(path,path+length,u)!=path+length;
    }
    int select(int root,int bound){
        int size=reach(root,bound,false),v=-1,best=INT32_MAX,n=0;
        bool greedy=rnd(5)>0;
        auto attempt=[&](int u){
            if(V[u].fixed>=0||seen(u)||(u==tabu&&!length))return;
            int d=greedy?cost(u)*5+rnd(7)+(V[u].type?-1:0):rnd(7);
            if(d<best){best=d;v=u;n=1;}
            else if(d==best&&!rnd(++n))v=u;
        };
        for(int i=0;i<min(bound,size);i++){
            int p=que[i];
            attempt(p/11);
            for(int j=0;j<deg(p);j++){
                int b=neighbor(p,j);
                if(b>=0&&mate[b]==OFF)attempt(b/11);
            }
        }
        return v;
    }
    bool next(double temp){
        length=0;
        if(!total())return false;
        int k=rnd(hc()+2)>=h(0);
        if(!count(k))k=1-k;
        int root=h(k)&&rnd(30)?hard[k][rnd(h(k))]:holes[k][rnd(count(k))];
        double e=E();
        int last=rnd(6)?1+rnd(7):12+rnd(17);
        for(int i=0;i<last;i++){
            int u=select(root,rnd(4)?5:15);
            if(u<0)break;
            path[length++]=u;
            colors(u);change(u);
            double de=E()-e;
            if(de<0||(de==0&&rnd(4))||de>6.0)break;
            int y=-1,value=0x3fffffff;
            for(auto [a,h0]:logH){
                if(hardpos[a]<0)continue;
                int v=degs[a]*9+rnd(21);
                if(value>v){y=a;value=v;}
            }
            if(y<0||(!rnd(5)&&de<.8))break;
            root=y;
        }
        if(!length)return false;
        double de=E()-e;
        if(de<=0||rnd.uniform()<=exp(-de/temp)){
            tabu=path[0];commit();return true;
        }
        undo();
        for(int j=length-1;j>=0;j--){int u=path[j];colors(u);V[u].type^=1;}
        return false;
    }
    void run(string f,int duration,int lim,double temp,double w,double l){
        cap=lim;weight=w;limiter=l;
        start();global(9);
        double t0=sec(),log=0,check=35,best=1e40;
        long iter=0,accept=0;
        for(;;){
            double t=sec()-t0;
            if(t>=log||t>=duration||!hc()){
                cerr<<"t "<<t<<" iter "<<iter<<" accept "<<accept<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" score "<<E()<<" best "<<best<<"\n";log=t+5;
                if(E()<best){best=E();dump(f+".best");status(f,3000);}
            }
            if(t>=duration||(!hc()&&!count(1)))break;
            for(int i=0;i<4096&&total();i++){accept+=next(temp);iter++;}
            refresh(cap);
            if(t>=check||!hc()){global(7);check=t+35;}
        }
        global(12);dump(f+".last");status(f+".last",5000);
    }
};
int main(int argc,char**argv){
    if(argc<11)return 2;
    rnd.x=argc>11?atoi(argv[11]):28871;
    Cascade s;s.load(stoi(argv[1]),stoi(argv[2]),stoi(argv[3]),argv[4]);
    s.run(argv[5],atoi(argv[6]),atoi(argv[10]),atof(argv[7]),atof(argv[8]),atof(argv[9]));
}
