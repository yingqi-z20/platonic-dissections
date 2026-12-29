// Local bounded search for joint type changes starting at deficient alternating trees.
// Only a search procedure. Any solution is verified by an independent complete pass.
#define TETRA
#include "../flex.cpp"
struct Branch:Flex {
    vector<char> forbid;
    int avail[2],best=1000000,record=1000000;
    long long nodes=0;
    double start=0,seconds=1;
    int horizon=55,branch=14,limit=16;
    bool done=false;
    double elapsed()const{return double(clock())/CLOCKS_PER_SEC-start;}
    void rollback(int ml,int hl){
        while((int)logmate.size()>ml){
            auto [p,m]=logmate.back();logmate.pop_back();auto &z=holes[side(p)];
            if(mate[p]==FREE)z.del(p);if(m==FREE)z.ins(p);mate[p]=m;
        }
        while((int)loghard.size()>hl){
            auto [p,b]=loghard.back();loghard.pop_back();auto &z=hard[side(p)];
            if(b)z.ins(p);else z.del(p);
        }
    }
    vector<int> pool(int n,int k){
        vector<int> out;
        auto append=[&](int i){if(!forbid[i]&&V[i].fixed<0&&V[i].type==k)out.push_back(i);};
        for(int i=0;i<n;i++){
            int a=q[i];append(a/11);
            for(int j=0;j<adj[a].n;j++)append(adj[a].dst[j]/11);
        }
        sort(out.begin(),out.end());
        out.erase(unique(out.begin(),out.end()),out.end());
        return out;
    }
    int found=0;
    void search(int depth){
        if((++nodes&1023)==1&&elapsed()>seconds){done=true;return;}
        int shortest=1000000,kind=-1;
        int hardcnt[2]{};
        vector<int> choice;
        cap=horizon;
        for(int pass=0;pass<2;pass++){
            for(int k=0;k<2;k++){
                vector<int> todo=holes[k].a;
                for(int p:todo)if(mate[p]==FREE){
                    int m=reach(p);
                    if(!m||m>cap)continue;
                    if(!avail[k])return;
                    if(m<=horizon)hardcnt[k]++;
                    if(m>branch*2&&kind>=0)continue;
                    auto z=pool(min(m,branch*2),k);
                    if(z.empty()&&m<=branch*2)return;
                    int score0=z.size()+max(0,m-branch*2);
                    if(!z.empty()&&score0<shortest){
                        kind=k;shortest=score0;choice=std::move(z);
                    }
                }
            }
            if(pass||kind>=0||!score()||count(0)!=count(1))break;
            cap=mate.size();
        }
        cap=horizon;
        if(score()<best){
            best=score();save(prefix+".best");
            cerr<<elapsed()<<" s node "<<nodes<<" depth "<<depth<<" free "<<count(0)<<" "<<count(1)<<" small "<<hardcnt[0]<<" "<<hardcnt[1]<<endl;
        }
        if(!score()){save(prefix+".sol");cerr<<"solved\n";done=true;return;}
        int cost=30*(hardcnt[0]+hardcnt[1])+score();
        if(cost<record){save(prefix+".tight");record=cost;}
        if(depth>=limit)return;
        if(kind<0){
            kind=(count(1)>count(0));
            if(!avail[kind]||!count(kind))return;
            int v=holes[kind].sample();
            int m=reach(v,false);
            choice=pool(min(m,branch*2),kind);
        }
        for(int j=choice.size();j>1;j--)swap(choice[j-1],choice[rnd(j)]);
        int n=min(branch,int(choice.size()));
        vector<pair<int,int>> pref;
        int ml=logmate.size(),hl=loghard.size();
        for(int l=0;l<n;l++){
            int u=choice[l];Flex::move(u);
            int estimate=0;
            for(int k=0;k<2;k++)estimate+=h(k);
            pref.emplace_back(9*estimate+score()+rnd(9),u);
            rollback(ml,hl);
        }
        sort(pref.begin(),pref.end());
        avail[kind]--;
        for(auto [e,u]:pref){
            assert(!forbid[u]);forbid[u]=1;
            Flex::move(u);V[u].type^=1;
            search(depth+1);
            V[u].type^=1;rollback(ml,hl);
            if(done)break;
        }
        avail[kind]++;
        for(auto [e,u]:pref)forbid[u]=0;
    }
    void run(){
        start=double(clock())/CLOCKS_PER_SEC;
        forbid.assign(V.size(),0);cap=horizon;
        for(auto &z:hard)z.init(mate.size());recheck(true);
        int diff=balance();
        for(int k=0;!done&&k<=limit;k++){
            int h=limit;limit=2*k+abs(diff);avail[0]=k+max(0,-diff);avail[1]=k+max(0,diff);
            search(0);commit();
            cerr<<"depth "<<limit<<" visited "<<nodes<<" time "<<elapsed()<<" best "<<best<<" tight "<<record<<endl;
            limit=h;
        }
    }
};
int main(int argc,char**argv){
    assert(argc>=5);
    Branch t;t.prefix=argv[3];t.seconds=stod(argv[4]);
    if(argc>5)t.horizon=stoi(argv[5]);if(argc>6)t.branch=stoi(argv[6]);if(argc>7)rnd.x=stoll(argv[7]);
    t.read(argv[1],argv[2]);t.repair();t.run();
}
