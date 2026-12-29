#include "base.hpp"
#include <cmath>
// Each shift w requires c_w R_j units on its translated copy of orbit j.
// Derive inequalities from flow cuts. Only exclude by integer weighted sums.
struct LP {
    static constexpr int CAP=160;
    int n,m,nb[12],basic[CAP];
    struct Inequality{int a[12]={},rhs=0;};
    Inequality used[CAP];
    struct Row{double coef[12]={},b=0;};
    Row row[CAP],obj;
    void start(int r,int mult[],int mx){
        n=r;m=n;obj={};
        for(int i=0;i<n;i++){
            nb[i]=i;basic[i]=n+i;
            used[i]={};used[i].a[i]=mx;used[i].rhs=mult[i];
            // use original slack mx * (U - X), initially nonbasic
            row[i]={};row[i].b=double(mult[i])/mx;row[i].coef[i]=1./mx;
            basic[i]=i;nb[i]=n+i;
            obj.b+=row[i].b;obj.coef[i]=1./mx;
        }
    }
    void sub(Row&a,const Row&b,double c){
        for(int i=0;i<n;i++)a.coef[i]-=c*b.coef[i];
        a.b-=c*b.b;
    }
    void pivot(int k,int j){
        double g=1./row[k].coef[j];
        row[k].coef[j]=1.;
        for(int i=0;i<n;i++)row[k].coef[i]*=g;
        row[k].b*=g;
        auto up=[&](Row&a){
            double c=a.coef[j];a.coef[j]=0.;
            if(fabs(c)>1e-14)sub(a,row[k],c);
        };
        for(int i=0;i<m;i++)if(i!=k)up(row[i]);
        up(obj);
        swap(nb[j],basic[k]);
    }
    bool impose(Inequality f){
        if(m>=CAP)return false;
        used[m]=f;basic[m]=n+m;
        Row &h=row[m];h={};h.b=f.rhs;
        for(int i=0;i<n;i++)if(nb[i]<n)h.coef[i]+=f.a[nb[i]];
        for(int i=0;i<m;i++)if(basic[i]<n&&f.a[basic[i]])sub(h,row[i],f.a[basic[i]]);
        if(h.b>=-1e-7)return false;
        m++;
        for(int t=0;t<96;t++){
            int k=-1;
            for(int i=0;i<m;i++)if(row[i].b<-1e-7&&(k<0||basic[i]<basic[k]))k=i;
            if(k<0)return true;
            int j=-1;double r=1e40;
            for(int i=0;i<n;i++)if(row[k].coef[i]<-1e-8){
                double s=-obj.coef[i]/row[k].coef[i];
                if(s<r-1e-9||(abs(s-r)<1e-9&&(j<0||nb[i]<nb[j]))){r=s;j=i;}
            }
            if(j<0)return false;
            pivot(k,j);
        }
        return false;
    }
    bool prove(int goal){
        long long b=0,a[12]={};
        for(int i=0;i<n;i++)if(nb[i]>=n&&obj.coef[i]>1e-10){
            auto f=used[nb[i]-n];
            if(obj.coef[i]>1e4)return false;
            long long k=llround(1.e8*obj.coef[i]);
            b+=k*f.rhs;
            for(int j=0;j<n;j++)a[j]+=k*f.a[j];
        }
        return b<goal*(*min_element(a,a+n));
    }
};
struct Flow{
    static constexpr int CAP=480;
    int ns,nt,he[CAP],to[7000],nx[7000],lv[CAP],qu[CAP],cur[CAP],nedge;
    double cap[7000];
    void add(int i,int j,double c){
        to[nedge]=j;cap[nedge]=c;nx[nedge]=he[i];he[i]=nedge++;
        to[nedge]=i;cap[nedge]=0;nx[nedge]=he[j];he[j]=nedge++;
        assert(nedge<=7000);
    }
    bool bfs(){
        fill(lv,lv+nt+1,-1);qu[0]=ns;lv[ns]=0;
        for(int k=0,n=1;k<n;k++){
            int u=qu[k];
            for(int e=he[u];e!=-1;e=nx[e])if(cap[e]>1e-7&&lv[to[e]]<0){
                int v=to[e];lv[v]=lv[u]+1;
                if(v==nt)return true;
                qu[n++]=v;
            }
        }
        return false;
    }
    double dfs(int u,double z){
        if(u==nt)return z;
        double sent=0;
        for(int &e=cur[u];e!=-1;e=nx[e])if(cap[e]>1e-7&&lv[to[e]]==lv[u]+1){
            double g=dfs(to[e],min(cap[e],z-sent));cap[e]-=g;cap[e^1]+=g;sent+=g;
            if(z-sent<=1e-7)break;
        }
        return sent;
    }
    double run(){
        double sent=0;
        while(bfs()){
            copy(he,he+nt+1,cur);sent+=dfs(ns,1e5);
        }
        return sent;
    }
};
struct Tester:Data{
    LP lp;Flow f;
    int n,c[11],wl[11],wi[11][12],trials;
    int pass(array<int,7> extra){
        int times[56]={};
        for(int w=0;w<nW;w++)if(*max_element(W[w].begin(),W[w].end())==d)times[w]++;
        for(int v:extra)times[v]++;
        n=0;
        for(int w=0;w<nW;w++)if(times[w]){c[n]=times[w];wl[n++]=w;}
        int mx=*max_element(c,c+n);
        int base=n*r;
        f.ns=base+nT;f.nt=f.ns+1;assert(f.nt<Flow::CAP);
        f.nedge=0;fill(f.he,f.he+f.nt+1,-1);
        for(int i=0;i<n;i++){
            for(int j=0;j<r;j++){
                wi[i][j]=f.nedge;f.add(f.ns,i*r+j,0);
            }
            for(int a=0;a<nS;a++)f.add(i*r+orb[a],base+dst[wl[i]][a],1000);
        }
        for(int i=0;i<nT;i++)f.add(base+i,f.nt,1.);
        lp.start(r,mult,mx);
        double capacity[7000];copy(f.cap,f.cap+f.nedge,capacity);
        for(int iter=0;iter<42;iter++){
            if(lp.obj.b<need-1e-7&&lp.prove(need))return 0;
            double x[12]={};
            for(int i=0;i<lp.m;i++)if(lp.basic[i]<r)x[lp.basic[i]]=lp.row[i].b;
            double scale=need/lp.obj.b;
            copy(capacity,capacity+f.nedge,f.cap);
            for(int i=0;i<n;i++)for(int j=0;j<r;j++)f.cap[wi[i][j]]=c[i]*x[j]*scale;
            trials++;
            double z=f.run();
            if(z>nT-1e-5)return 1;
            LP::Inequality row;
            // Recalculate the exact neighbourhood rather than relying on the flow value.
            bool touched[300]={};
            for(int i=0;i<n;i++){
                for(int j=0;j<r;j++)if(f.lv[i*r+j]>=0)row.a[j]+=c[i];
                for(int p=0;p<nS;p++)if(f.lv[i*r+orb[p]]>=0)touched[dst[wl[i]][p]]=true;
            }
            row.rhs=count(touched,touched+nT,true);
            if(!lp.impose(row))return 2;
        }
        return 2;
    }
};
int main(int argc,char**argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);assert(argc==3);
    Tester t;t.init(stoi(argv[1]),stoi(argv[2]));t.trials=0;
    array<int,7>b;int stats[3]={};
    int seen=0;
    while(cin>>b[0]){
        for(int i=1;i<7;i++){cin>>b[i];assert(cin);}
        int v=t.pass(b);stats[v]++;
        if(v)for(int i=0;i<7;i++)cout<<b[i]<<(i==6?'\n':' ');
        if(++seen%2000==0)cerr<<"step "<<seen<<" rejected "<<stats[0]<<" flow "<<t.trials<<endl;
    }
    cerr<<"layer "<<t.N<<" d "<<t.d<<" excluded "<<stats[0]<<" remaining "<<stats[1]+stats[2]<<" budget "<<stats[2]<<" trials "<<t.trials<<endl;
}
