#define ANCHOR_LIBRARY
#include "anchor.cpp"
struct Prop:Anchor{
    vector<array<vector<int>,2>> implications;
    vector<int> num;
    vector<int> path;
    void imply(string fn){
        ifstream f(fn);int n,b,m;
        f>>n>>b>>m;assert(f);
        num.assign(M,0);implications.resize(n+1);
        vector<int> id(n+1);
        for(int i=1;i<=n;i++){id[i]=site(f);num[id[i]]=i;}
        for(int j=0;j<b;j++){
            int z;f>>z;
            int u=id[abs(z)];assert(V[u].type==(z<0));V[u].fixed=V[u].type;
        }
        auto add=[&](int x,int y){implications[abs(x)][x>0].push_back(2*id[abs(y)]+(y>0));};
        for(int j=0;j<m;j++){int x,y;f>>x>>y;add(x,y);add(-y,-x);}
        int bad=0;for(int u:id)if(num[u])for(int a:implications[num[u]][V[u].type])bad+=(V[a/2].type!=a%2);
        cerr<<"violations "<<bad<<"\n";
    }
    bool closure(int u){
        if(V[u].fixed!=-1||path.size()>=28||find(path.begin(),path.end(),u)!=path.end())return false;
        path.push_back(u);change(u);
        if(num[u])for(int a:implications[num[u]][V[u].type]){
            if(V[a/2].type!=a%2&&!closure(a/2))return false;
        }
        return true;
    }
    int propose(double temp){
        int k=rnd(hc()+1)>=h(0);
        if(!count(k))k=1-k;
        int root=h(k)?hard[k][rnd(h(k))]:holes[k][rnd(count(k))];
        if(k&&rnd(20)==0)root=holes[k][rnd(count(k))];
        int u=pick(k,tabu,rnd(3)?8:22,root);
        if(u<0)return 0;
        path.clear();double e0=E();
        int lim=1+rnd(3)+(rnd(3)?0:rnd(10));
        for(int i=0;i<lim&&u>=0;i++){
            int from=logH.size();
            if(!closure(u))goto bad;
            if(i+1==lim||E()<e0||(E()==e0&&rnd(2))||E()>e0+5)break;
            k=V[u].type;int p=fresh(k,from);
            if(p<0)p=fresh(k^=1,from);
            if(p<0&&rnd(3))break;
            u=pick(k,u,10,p);
            if(find(path.begin(),path.end(),u)!=path.end())break;
        }
        if(E()<=e0||rnd.uniform()<=exp((e0-E())/temp)){
            commit();tabu=path[0];return 1;
        }
        bad:undo();for(int x:path)V[x].type^=1;return 0;
    }
    void runp(string name,int secs,int lim,double temp,double w,double l){
        cap=lim;weight=w;limiter=l;
        int it=0,good=0;double start=sec(),next=0,best=1e30;
        global(10);
        while(true){
            if(sec()-start>=next||!total()){
                cerr<<"t "<<sec()-start<<" it "<<it<<" good "<<good<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" score "<<E()<<" best "<<best<<"\n";
                if(E()<best){best=E();dump(name+".best");status(name,3000);}
                next=sec()-start+8;
            }
            if(sec()-start>=secs||(!hc()&&!count(1)))break;
            for(int i=0;i<8192&&total();i++,it++)good+=propose(temp);
            refresh(cap);
            if(it%524288==0||!hc())global(8);
        }
        global(9);dump(name+".last");status(name+".last",3000);
    }
};
int main(int argc,char**argv){
    if(argc<13)return 2;
    rnd.x=argc>13?atoi(argv[13]):1934;
    Prop s;
    s.load(stoi(argv[1]),stoi(argv[2]),stoi(argv[3]),argv[4]);
    s.cap=atoi(argv[10]);
    if(string(argv[11])!="-")s.install(argv[11],-1,-1);
    s.imply(argv[12]);
    s.runp(argv[5],atoi(argv[6]),atoi(argv[10]),atof(argv[7]),atof(argv[8]),atof(argv[9]));
}
