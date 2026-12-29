// Diagnose alternating paths inside single cubes and identify favorable sites.
#define CUBE_LIBRARY
#include "cube.cpp"
struct Strata:Cube{
    vector<short> label;
    void labelcut(int k){
        vector<int> q=holes[k];int sign=2*k-1;
        for(int p:q){assert(label[p]==0);label[p]=sign;}
        for(size_t i=0;i<q.size();i++){
            int a=q[i];int d=label[a];
            for(int j=0;j<deg(a);j++){
                int b=neighbor(a,j);if(b<0||mate[b]==OFF)continue;
                if(label[b]){assert(label[b]*sign>0);continue;}
                int t=mate[b];assert(t>=0);label[b]=d;
                if(!label[t]){label[t]=d+sign;q.push_back(t);}
            }
        }
        int far=0;for(int p:q)far=max(far,abs(int(label[p])));
        cerr<<"reach "<<k<<" slots "<<q.size()<<" distance "<<far<<"\n";
    }
    vector<int> wanted[2][12];
    int value(int u){
        int k=V[u].type,loss=0;
        for(int p=11*u;p<11*u+11;p++){
            if(k==side(p)){
                if(label[p]*(2*k-1)<=0)loss++;
            }else{
                bool good=false;
                for(int j=0;j<deg(p);j++){
                    int b=neighbor(p,j);
                    if(b>=0&&label[b]*(2*k-1)>0){good=true;break;}
                }
                if(!good)loss++;
            }
        }
        return loss;
    }
    void scan(){
        global(25);label.assign(11*M,0);
        labelcut(0);labelcut(1);
        for(auto &g:wanted)for(auto &x:g)x.clear();
        for(int u=0;u<M;u++)if(V[u].fixed<0)wanted[V[u].type][value(u)].push_back(u);
        for(int k=0;k<=1;k++){
            cerr<<"side "<<k<<" loss:";
            for(auto &x:wanted[k])cerr<<" "<<x.size();
            cerr<<"\n";
        }
    }
    void trial(){
        for(int k=0;k<=1;k++){
            int hist[12]={};
            if(count(k)<11)continue;
            auto &pool=wanted[k][0];
            for(int j=0;j<500&&!pool.empty();j++){
                int u=pool[rnd(pool.size())];
                int prior=count(k^1);
                change(u);
                int dif=count(k^1)-prior;assert(dif>=0&&dif<=11);
                hist[dif]++;
                undo();V[u].type^=1;
            }
            cerr<<"trial "<<k<<" cap "<<cap<<" growth";
            for(int cnt:hist)cerr<<" "<<cnt;
            cerr<<"\n";
        }
    }
};
#ifndef STRATA_LIBRARY
int main(int argc,char**argv){
    assert(argc>=3);cin.tie(nullptr);ios::sync_with_stdio(false);
    Strata z;z.build(stoi(argv[1]),argv[2]);z.scan();
    for(int k:{20,100,800,4000}){z.cap=k;z.trial();}
}
#endif
