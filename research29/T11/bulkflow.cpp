// Apply a library of zero short-deficiency bulk changes in the DM donor region.
#define TRANSFER_LIBRARY
#include "transfer.cpp"
struct Flow:Transfer{
    using Pat=array<int,9>;
    struct Move{array<X,9>d;};
    vector<Move> forms;
    void init(string file){
        ifstream f(file);assert(f);
        while(true){
            Move t;
            for(X& p:t.d)for(int&x:p)f>>x;
            if(!f)break;
            forms.push_back(t);
        }
        cerr<<"forms "<<forms.size()<<"\n";
    }
    int potential(int u){
        int n=0;
        for(int p=u*11+3;p<(u+1)*11;p++)if(sig[p]==2)n++;
        return n;
    }
    int stats[31]={},testcost[31]={};
    bool apply(Pat &p,int gain,int price){
        a0=count(0);b0=count(1);h0=h(0);h1=h(1);
        for(int j=5;j<9;j++)change(p[j]);
        for(int j=0;j<5;j++)change(p[j]);
        if(hc()<=h0+h1+11){
            vector<int> pending;
            for(auto [p,b]:logM)if(freep(p)&&b>=OFF&&find(pending.begin(),pending.end(),p)==pending.end())pending.push_back(p);
            for(int k:{1,0})for(int t:pending)if(freep(t)&&side(t)==k)reach(t,cap*3,true);
        }
        stats[max(0,min(30,hc()-h0-h1))]++;
        if(hc()<=h0+h1+1){
            int d=estimate();
            static int times=0;
            if(times++<14)cerr<<"test dh "<<hc()-h0-h1<<" holes "<<count(0)-a0<<" "<<count(1)-b0<<" predicted "<<d<<"\n";
            testcost[max(0,min(30,15+d))]++;
            if(d+price*(hc()-h0-h1)<=-gain){
                commit();pred-=d;return true;
            }
        }
        undo();
        for(int u:p)V[u].type^=1;
        return false;
    }
    void scan(int phase,int chunk,int gain,int price,int maxtry){
        vector<int> list;
        for(int u=0;u<M;u++)if(V[u].fixed<0&&V[u].type){
            auto x=V[u].x;int c=(x[1]+2*x[2]+3*x[3]+phase)%11;
            if(c==0||c==2)list.push_back(u);
        }
        for(int j=1;j<int(list.size());j++)swap(list[j],list[rnd(j+1)]);
        int nh=0,t=0,ok=0;pred=0;
        int hist[20]={},used[20]={};
        bool enough=false;
        for(int u:list){
            auto x=V[u].x;bool rev=(x[1]+2*x[2]+3*x[3]+phase)%11==2;
            if(!V[u].type)continue;
            int start=rnd(forms.size());
            for(int a=0;a<(int)forms.size();a++){
                auto &m=forms[(a+start)%forms.size()];
                Pat w;
                int avail=0;bool fine=true,st=0;
                for(int j=0;j<9;j++){
                    X p;for(int k=0;k<4;k++)p[k]=x[k]+m.d[j][rev?3-k:k];
                    int l=index(p);w[j]=l;
                    if(l<0||V[l].fixed!=-1||V[l].type!=(j<5)){fine=false;break;}
                    if(j<5)avail+=potential(l);
                }
                if(!fine)continue;
                nh++;
                if(avail<gain)continue;
                int q=min(19,(N-x[v])/10);
                t++;hist[q]++;
                if(apply(w,gain,price)){used[q]++;ok++;st=true;}
                if(pred>=chunk||t>=maxtry){enough=true;break;}
                if(st)break;
            }
            if(enough)break;
        }
        cerr<<"dh dist";for(int j:stats)cerr<<" "<<j;cerr<<"\n";
        cerr<<"cost";for(int j:testcost)cerr<<" "<<j;cerr<<"\n";
        cerr<<"similar "<<nh<<" test "<<t<<" ok "<<ok<<" pred "<<pred<<"\n";
        cerr<<"by radius";for(int k=0;k<20;k++)if(hist[k])cerr<<" "<<k*10<<":"<<used[k]<<"/"<<hist[k];cerr<<"\n";
    }
    void goF(string path,int rounds,int lim,int phase,int chunk,int gain,int price,int maxtry){
        cap=lim;
        double best=1e30;
        for(int r=0;;r++){
            global(12);mark();
            double val=count(1)+price*hc();
            cerr<<"ROUND "<<r<<" t "<<sec()<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" val "<<val<<"\n";
            if(val<best){best=val;dump(path+".best");status(path,3000);}
            if(r>=rounds||!count(1))break;
            scan(phase,chunk,gain,price,maxtry);
            if(pred<=0)break;
        }
        dump(path+".last");
    }
};
#ifndef FLOW_LIBRARY
int main(int argc,char**argv){
    if(argc<13)return 2;
    rnd.x=argc>13?atoi(argv[13]):1771;
    Flow s;s.init(argv[6]);
    s.load(stoi(argv[1]),stoi(argv[2]),stoi(argv[3]),argv[4]);
    s.goF(argv[5],atoi(argv[7]),atoi(argv[8]),atoi(argv[9]),atoi(argv[10]),atoi(argv[11]),atoi(argv[12]),argc>14?atoi(argv[14]):4000);
}
#endif
