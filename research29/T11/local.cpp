// Local search with a fixed exterior cut. Soft A deficits are left to a later global matching.
#define GUIDED_LIBRARY
#include "guided.cpp"
using X=array<int,4>;
struct Local:Guided{
    int v,r,axis[3];vector<array<char,3>> original;vector<int>mask;
    int index(X x){
        if(*min_element(x.begin(),x.end())<0||x[v]<N-r)return -1;
        int i=x[axis[0]],j=x[axis[1]],k=x[axis[2]];
        return M-comb(r-i+3)+j*(2*(r-i)+3-j)/2+k;
    }
    void load(int n,int vert,int radius,const string&src){
        N=n;v=vert;r=radius;
        for(int i=0,t=0;i<4;i++)if(i!=v)axis[t++]=i;
        M=comb(r+3);
        adj.resize(M);V.resize(M);mate.assign(11*M,OFF);tag.resize(11*M);hardpos.assign(11*M,-1);
        que.resize(8*MAX_LOCAL+12);par.resize(que.size());mask.assign(M,0);original.resize(M);
        ifstream in("tmp/seed");assert(in);
        Step distinct[12];int nd=0,deg[11]={};
        for(int g=0;g<24;g++){
            auto &s=step[g];
            for(int &x:s.d)in>>x;
            in>>s.a>>s.b;
            int t=0;while(t<nd&&!equal(s.d,s.d+4,distinct[t].d))t++;
            if(t==nd)distinct[nd++]=s;
            int l=s.a,h=s.b;
            sg[l][h-3]=g;
            for(int k:{l,h}){
                int j=deg[k]++;
                slotEdge[k][j]=g;offset[k][j]=t+12*(k>=3);target[k][j]=l+h-k;
            }
        }
        ifstream f(src);assert(f);int cnt=0;
        bool packed=f.peek()=='@';
        if(packed){char c;int nn,vv,rr;f>>c>>nn>>vv>>rr;assert(nn==n&&vv==v&&rr==r);}
        for(int x=0;x<=n;x++)for(int y=0;y<=n-x;y++)for(int z=0;z<=n-x-y;z++){
            X q={x,y,z,n-x-y-z};
            if(packed&&q[v]<n-r-7)continue;
            array<char,3> l{};
            f>>l[0];if(l[0]!='.')f>>l[1]>>l[2];assert(f);
            if(q[v]<n-r-7)continue;
            int u=index(q);
            if(u>=0){
                cnt++;
                original[u]=l;
                auto &s=V[u];
                copy(q.begin(),q.end(),s.x);
                s.type=l[0]=='.';s.fixed=q[v]<n-r+7?s.type:-1;
                if(*min_element(q.begin(),q.end())<2)s.fixed=0;
                for(int j=0;j<12;j++){
                    X a,b;
                    for(int k=0;k<4;k++){a[k]=q[k]+distinct[j].d[k];b[k]=q[k]-distinct[j].d[k];}
                    adj[u].id[j]=11*(min({a[0],a[1],a[2],a[3]})>=2?index(a):-1);
                    adj[u].id[12+j]=11*index(b);
                }
                if(s.fixed==-1)for(int k=3;k<11;k++){
                    bool ok=false;
                    for(int j=0;j<3;j++)if(neighbor(11*u+k,j)>=0)ok=true;
                    if(!ok)s.fixed=0;
                }
                assert(s.fixed==-1||s.type==s.fixed);
            }
            if(l[0]=='.')continue;
            for(int a=0;a<3;a++){
                int g=l[a]-65;if(g<0)continue;
                X y1;for(int k=0;k<4;k++)y1[k]=q[k]+step[g].d[k];
                int b=step[g].b,t=index(y1);
                if(u>=0&&t>=0){
                    mate[11*u+a]=11*t+b;mate[11*t+b]=11*u+a;
                }else if(u>=0)mask[u]|=1<<a;
                else if(t>=0)mask[t]|=1<<b;
            }
        }
        assert(cnt==M);
        for(int u=0;u<M;u++)for(int k=0;k<11;k++){
            int p=11*u+k;
            if(mate[p]==OFF&&side(p)==V[u].type&&!(mask[u]>>k&1))addfree(p);
        }
        cerr<<"N="<<n<<" v="<<v<<" r="<<r<<" M="<<M<<" free "<<count(0)<<" "<<count(1)<<"\n";
    }
    void dump(const string&path){
        ofstream f(path+".part");assert(f);
        for(int u=0;u<M;u++){
            if(V[u].type)f<<'.';
            else for(int a=0;a<3;a++){
                int t=mate[11*u+a];
                if(t==OFF){assert(mask[u]>>a&1);f<<original[u][a];}
                else f<<(t<0?'?':char(sg[a][t%11-3]+65));
            }
            if((u+1)%100==0)f<<'\n';
        }
        f<<'\n';f.close();int rc=rename((path+".part").c_str(),path.c_str());assert(!rc);
    }
    double penalty;
    double quality(){return hc()+penalty*(count(1)-h(1));}
    int attempt(double temp){
        int k=(rnd(hc()+count(1)/4+1)>=h(0));
        if(!count(k))k=1-k;
        int root=-1;
        if(k==1&&count(1)>0&&rnd(2))root=holes[1][rnd(count(1))];
        int u=pick(k,tabu,rnd(3)?7:32,root);
        if(u<0)return 0;
        int path[12],n=0;
        double e0=quality();
        int lim=1+rnd(2)+(rnd(2)?0:rnd(7));
        while(n<lim&&u>=0){
            int from=logH.size();
            path[n++]=u;change(u);
            if(n==lim||quality()<e0||(quality()==e0&&rnd(2)))break;
            k^=1;
            int p=fresh(k,from);
            if(p<0&&rnd(2))break;
            u=pick(k,u,12,p);
            for(int j=0;j<n;j++)if(path[j]==u)u=-1;
        }
        double de=quality()-e0;
        if(de>0&&rnd.uniform()>exp(-de/temp)){
            undo();
            for(int j=0;j<n;j++)V[path[j]].type^=1;
            return 0;
        }
        commit();tabu=path[0];return 1;
    }
    void localrun(string path,int seconds,double temp,double weight,int lim){
        cap=lim;penalty=weight;
        double start=sec(),next=0,ck=0,best=1e30;
        int it=0,good=0,interval=16384;
        refresh(cap);
        for(;;){
            double t=sec()-start;
            if(t>=next||t>=seconds){
                cerr<<"t "<<t<<" it "<<it<<" good "<<good<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" score "<<quality()<<" best "<<best<<"\n";
                next=t+5;
            }
            if((t>=ck||t>=seconds)&&quality()<best){
                dump(path+".best");best=quality();ck=t+6;
            }
            if(t>=seconds||!quality())break;
            for(int j=0;j<interval&&total();j++,it++)good+=attempt(temp);
            refresh(cap);
            if(it%262144==0)global(4);
        }
        global(8);dump(path+".last");status(path,2000);
    }
};
#ifndef LOCAL_LIBRARY
int main(int argc,char **argv){
    if(argc<7)return 2;
    rnd.x=argc>10?atoi(argv[10]):417;
    Local s;s.load(stoi(argv[1]),stoi(argv[2]),stoi(argv[3]),argv[4]);
    s.localrun(argv[5],atoi(argv[6]),argc>7?atof(argv[7]):.18,argc>8?atof(argv[8]):.25,argc>9?atoi(argv[9]):75);
}
#endif
