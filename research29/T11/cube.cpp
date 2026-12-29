// Search only one of the four independent cubes, with all crossing darts fixed.
#define COLLAR_LIBRARY
#include "collar.cpp"
#define PRESSURE_LIBRARY
#define X X4
#include "pressure.cpp"
#undef X
struct Cube:Pressure{
    Corner c;
    vector<int> mask;
    vector<char> tag0;
    void build(int which,string file,int protect=0){
        M=::M;N=550-which/10;v=which%10;
        P p{0,1,2,3};do{G.push_back(p);}while(next_permutation(p.begin(),p.end()));
        adj.resize(M);V.resize(M);mate.assign(11*M,OFF);tag.resize(11*M);hardpos.assign(11*M,-1);
        que.resize(8*MAX_LOCAL+12);par.resize(que.size());mask.assign(M,0);
        Step distinct[12];int nd=0,deg[11]={};
        for(int g=0;g<24;g++){
            auto &s=step[g];
            for(int i=0;i<4;i++){cin>>s.d[i];L[g].d[i]=s.d[i];}
            cin>>s.a>>s.b;L[g].a=s.a;L[g].b=s.b;ab[s.a][s.b-3]=g;
            int t=0;while(t<nd&&!equal(s.d,s.d+4,distinct[t].d))t++;
            if(t==nd)distinct[nd++]=s;
            int l=s.a,h=s.b;
            sg[l][h-3]=g;
            for(int k:{l,h}){
                int j=deg[k]++;
                slotEdge[k][j]=g;offset[k][j]=t+12*(k>=3);target[k][j]=l+h-k;
            }
        }
        for(int layer=1;layer<=which/10;layer++){
            int h,q;cin>>h>>q;assert(h==layer);
            Corner A[4];for(int j=0;j<4;j++)A[j].read(h,j,q);
            for(int i=0;i<4;i++)for(int j=i+1;j<4;j++){
                int a,b;cin>>a>>b;assert(i==a&&b==j);string &s=table[i][j];s.clear();
                for(int k=0;k<107;k++){string r;cin>>r;assert(r.size()==107*11*3);s+=r;}
            }
            if(layer==which/10)c=A[v];
        }
        // Build just the crossing edges.
        c.apex.clear();c.m=1000;
        c.type.assign(M,-1);c.fixed.assign(M*11,-1);
        for(int i=0;i<K+7;i++)for(int j=0;j<K+7;j++)for(int k=0;k<K+7;k++){
            X x={i,j,k};if(hi(x)<K-3)continue;
            int u=::id(x);
            for(int g=0;g<24;g++){
                X y=c.image(x,g);if(lo(y)<0)continue;
                int z=::id(y);
                if((u<0)!=(z<0)&&c.exterior(x,y,g))c.install(u,z,g);
            }
        }
        tag0.resize(M);ifstream f(file);assert(f);
        for(int u=0;u<M;u++){
            X x=point(u);auto &s=V[u];s.x[v]=N-rad(x);
            for(int i=0;i<3;i++)s.x[c.axis[i+1]]=x[i];
            for(int j=0;j<12;j++){
                X a,b;
                for(int k=0;k<3;k++){int d=distinct[j].d[c.axis[k+1]];a[k]=x[k]+d;b[k]=x[k]-d;}
                adj[u].id[j]=11*(lo(a)>=2?::id(a):-1);
                adj[u].id[12+j]=11*::id(b);
            }
            for(int i=0;i<11;i++)if(c.fixed[u*11+i]>=0){
                int g=c.physical[c.fixed[u*11+i]];
                mask[u]|=1<<(i>=3?step[g].b:step[g].a);
            }
            s.fixed=c.type[u];if(lo(x)<2)s.fixed=0;
            if(s.fixed<0)for(int k=3;k<11;k++){
                bool ok=false;
                for(int j=0;j<3;j++)if(neighbor(11*u+k,j)>=0)ok=true;
                if(!ok)s.fixed=0;
            }
            char ch;f>>ch;assert(f);
            s.type=tag0[u]=ch=='.';
            if(s.type!=s.fixed&&s.fixed>=0){
                assert(s.type&&s.fixed==0&&mask[u]==0);
                s.type=0;continue;
            }
            if(protect&&rad(x)<protect)s.fixed=s.type;
            if(s.type)continue;
            for(int a=0;a<3;a++){
                if(a)f>>ch;
                if(ch=='?')continue;
                int g=ch-65;assert(g>=0&&g<24);
                int k=step[g].a,j=0;while(slotEdge[k][j]!=g)j++;
                int t=11*u+k,b=neighbor(t,j);
                if(b>=0&&mate[b]==OFF&&mate[t]==OFF){mate[t]=b;mate[b]=t;}
            }
        }
        for(int u=0;u<M;u++)for(int k=0;k<11;k++){
            int p=11*u+k;
            if(mate[p]>=0&&(side(p)!=V[u].type||(mask[u]>>k&1))){
                int b=mate[p];mate[b]=mate[p]=OFF;
            }
        }
        int fx=0;
        for(int u=0;u<M;u++){
            fx+=V[u].fixed>=0;
            for(int k=0;k<11;k++){
                int p=11*u+k;
                if(mate[p]==OFF&&side(p)==V[u].type&&!(mask[u]>>k&1))addfree(p);
            }
        }
        cerr<<"cube "<<which<<" initial "<<count(0)<<" "<<count(1)<<" fixed "<<fx<<"\n";
        assert((count(0)-count(1))%11==0);
    }
    void output(string path){
        ofstream f(path+".part");assert(f);
        for(int u=0;u<M;u++){
            if(V[u].type)f<<'.';
            else for(int a=0;a<3;a++){
                int b=mate[11*u+a];
                f<<(b<0?'?':char(sg[a][b%11-3]+65));
            }
        }
        f<<'\n';f.close();assert(f);int rc=rename((path+".part").c_str(),path.c_str());assert(rc==0);
    }
    void search(string path,int duration,double temp,double w,double lim,int limit){
        cap=limit;weight=w;limiter=lim;
        double t0=sec(),next=0,best=1e20,tglobal=15;
        long long it=0,good=0;
        global(12);double previous=1e12;
        for(;;){
            double t=sec()-t0;
            if(t>=next||t>=duration){
                double val=hc()+.012*total();
                cerr<<"t "<<t<<" it "<<it<<" good "<<good<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" val "<<val<<" best "<<best<<"\n";
                if(val<best){output(path+".best");status(path,2000);best=val;}
                next=t+5;
            }
            if(t>=duration||!hc())break;
            for(int j=0;j<8192&&total()&&hc();j++,it++)good+=work(temp);
            refresh(cap);
            if(t>=tglobal||!hc()){global(7);tglobal=t+18;}
        }
        global(18);output(path+".last");status(path+".last",2000);
    }
};
#ifndef CUBE_LIBRARY
int main(int argc,char**argv){
    assert(argc>=5);
    cin.tie(nullptr);ios::sync_with_stdio(false);
    rnd.x=argc>9?atoi(argv[9]):19;
    Cube s;s.build(atoi(argv[1]),argv[2],argc>10?atoi(argv[10]):0);
    s.search(argv[3],atoi(argv[4]),argc>5?atof(argv[5]):.19,argc>6?atof(argv[6]):.25,argc>7?atof(argv[7]):.034,argc>8?atoi(argv[8]):35);
}
#endif
