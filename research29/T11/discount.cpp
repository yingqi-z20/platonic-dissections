// Search for local deformations which lower the number of receiving sites.
// Each newly forced finite obstruction must touch a site in the next move.
#define LOCAL_LIBRARY
#include "local.cpp"
struct Discount:Local{
    int forms=0,examine=0,pairs=0,hits=0;
    vector<int> affected(int p,int u){
        vector<int> out;
        auto add=[&](int z){
            if(z==u||V[z].fixed!=-1||V[z].type)return;
            out.push_back(z);
        };
        int sz=reach(p,cap,false);
        if(sz>cap)return out;
        for(int j=0;j<sz;j++){
            int a=que[j];add(a/11);
            for(int i=0;i<8;i++){
                int b=neighbor(a,i);
                if(b>=0)add(b/11);
            }
        }
        sort(out.begin(),out.end());out.erase(unique(out.begin(),out.end()),out.end());
        return out;
    }
    vector<int> options(int u){
        vector<int> w;bool first=true;
        for(auto [p,old]:logH){
            if(!side(p)&&hardpos[p]>=0&&!old){
                vector<int> s=affected(p,u);
                if(first)w=s;
                else{
                    int t=0;
                    for(int z:w)if(binary_search(s.begin(),s.end(),z))w[t++]=z;
                    w.resize(t);
                }
                if(w.empty())break;
                first=false;
            }
        }
        return w;
    }
    bool attempt(int u,int t,int z){
        if(!V[u].type||!V[t].type||V[z].type||u==t)return false;
        pairs++;
        int a=h(0),b=h(1),old=count(1);
        change(z);change(u);change(t);
        if(h(0)+h(1)<=a+b && count(1)<=old){
            commit();hits++;return true;
        }
        undo();V[z].type=0;V[u].type=V[t].type=1;return false;
    }
    void scan(int radius,int radius0){
        vector<vector<int>> pairlist(M);
        int singles=0,tests=0,dist[11]={};
        forms=examine=hits=pairs=0;
        cerr<<"before "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<"\n";
        vector<int> order;
        for(int u=0;u<M;u++)if(V[u].fixed==-1&&V[u].type&&N-V[u].x[v]<radius&&N-V[u].x[v]>=radius0){
            order.push_back(u);swap(order.back(),order[rnd(order.size())]);
        }
        for(int u:order)if(V[u].type){
            tests++;
            int a=h(0),b=h(1),old=count(1);change(u);
            int delta=h(0)-a;
            dist[min(10,max(0,delta))]++;
            if(hc()<=a+b&&count(1)<=old){
                commit();singles++;
            }else{
                vector<int> w=options(u);
                undo();V[u].type=1;
                examine+=!w.empty();forms+=w.size();
                for(int z:w){
                    bool ok=false;
                    for(int t:pairlist[z])if(attempt(u,t,z)){
                        ok=true;break;
                    }
                    if(ok)break;
                    pairlist[z].push_back(u);
                }
            }
            if(tests%10000==0)refresh(cap);
        }
        refresh(cap);
        cerr<<"checked "<<tests<<" single "<<singles<<" viable "<<examine<<" forms "<<forms<<" pairs "<<pairs<<" hits "<<hits<<" dist";
        for(int a:dist)cerr<<" "<<a;
        cerr<<" t "<<sec()<<"\n";
        cerr<<"after "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<"\n";
    }
    void go(string name,int lim,int passes,int radius,int from){
        cap=lim;
        global(10);
        for(int j=0;j<passes;j++){
            scan(radius,from);global(12);
            dump(name+"."+to_string(j));status(name+"."+to_string(j),4000);
        }
    }
};
#ifndef DISCOUNT_LIBRARY
int main(int argc,char**argv){
    if(argc<9)return 2;
    rnd.x=argc>10?atoi(argv[10]):1771;
    Discount s;
    s.load(stoi(argv[1]),stoi(argv[2]),stoi(argv[3]),argv[4]);
    s.go(argv[5],atoi(argv[6]),atoi(argv[7]),atoi(argv[8]),argc>9?atoi(argv[9]):0);
}
#endif
