// Repair the cut between the two residual regions by changing the endpoints
// of short chains. Approximate scoring is corrected by periodic maximum matching.
#define DISCOUNT_LIBRARY
#include "discount.cpp"
struct Transfer:Discount{
    vector<int> sig,donors;
    int ready,attempts,singles,swaps,multi,pred,wrong;
    void mark(){
        sig.assign(11*M,0);
        for(int k=0;k<2;k++){
            vector<int> q=holes[k];
            for(int p:q)sig[p]=1<<k;
            for(int i=0;i<int(q.size());i++){
                int p=q[i];
                for(int j=0;j<deg(p);j++){
                    int b=neighbor(p,j);
                    if(b<0||mate[b]<0||sig[b])continue;
                    int a=mate[b]; sig[b]=sig[a]=1<<k;
                    q.push_back(a);
                }
            }
            cerr<<" R"<<k<<"="<<q.size();
        }
        donors.clear();
        for(int u=0;u<M;u++)if(V[u].type&&V[u].fixed==-1){
            int cnt=0;
            for(int p=11*u+3;p<11*u+11;p++)cnt+=sig[p]==2;
            if(cnt)donors.push_back(u);
        }
        for(int j=1;j<int(donors.size());j++)swap(donors[j],donors[rnd(j+1)]);
        cerr<<" donors="<<donors.size()<<"\n";
    }
    int a0,b0,h0,h1;
    int estimate(){
        int d=count(1)-b0;
        if(count(0)==a0&&d==0&&hc()>=h0+h1)return 100;
        int open[136],n=0;
        for(auto [p,m]:logM)if(freep(p)&&m>=OFF){
            int k=0;while(k<n&&open[k]!=p)k++;
            if(k<n)continue;
            if(n==136)return 100;
            open[n++]=p;
            if(hardpos[p]>=0)continue;
            int sz=reach(p,cap,false);
            if(sz<=cap)continue;
            int target=2-side(p),good=0;
            for(int j=2;j<sz;j++)good+=sig[que[j]]==target;
            if(good>=max(2,sz/10))d--;
        }
        return d;
    }
    bool test(int mode,int price){
        int dh=hc()-h0-h1;
        if(dh>1||(mode!=1&&dh>0))return false;
        int diff=estimate();
        if(diff+price*dh>=0)return false;
        pred-=diff;
        if(mode==1)singles++;else if(mode==2)swaps++;else multi++;
        commit();return true;
    }
    void tryone(int u,int price){
        a0=count(0);b0=count(1);h0=h(0);h1=h(1);
        attempts++;
        change(u);
        if(test(1,price))return;
        if(h(0)<=h0+4){
            auto s=options(u);
            for(int j=1;j<int(s.size());j++)swap(s[j],s[rnd(j+1)]);
            for(int z:s){
                int m=logM.size(),c=logH.size();
                change(z);
                if(test(2,price))return;
                rollback(m,c);V[z].type^=1;
            }
        }
        undo();V[u].type^=1;
    }
    void goT(string path,int rounds,int lim,int price,int chunk){
        cap=lim;
        double best=1e30;
        for(int r=0;;r++){
            global(12);mark();
            double val=count(1)+price*hc();
            cerr<<"ROUND "<<r<<" t "<<sec()<<" free "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" val "<<val<<"\n";
            if(val<best){best=val;dump(path+".best");status(path,3000);}
            if(r>=rounds||!count(1))break;
            attempts=singles=swaps=multi=pred=wrong=0;
            for(int u:donors){
                if(V[u].type)tryone(u,price);
                if(pred>=chunk)break;
            }
            cerr<<"checked "<<attempts<<" single "<<singles<<" swaps "<<swaps<<" multi "<<multi<<" pred "<<pred<<"\n";
            if(!singles&&!swaps&&!multi)break;
        }
        dump(path+".last");
    }
};
#ifndef TRANSFER_LIBRARY
int main(int argc,char**argv){
    if(argc<10)return 2;
    rnd.x=argc>10?atoi(argv[10]):1771;
    Transfer s;
    s.load(stoi(argv[1]),stoi(argv[2]),stoi(argv[3]),argv[4]);
    s.goT(argv[5],atoi(argv[6]),atoi(argv[7]),atoi(argv[8]),atoi(argv[9]));
}
#endif
