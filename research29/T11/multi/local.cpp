#define FLOW_LIB
#include "flow.cpp"
struct Local:Flow{
    Holes hard[2];vector<int> rating;
    vector<pair<int,int>> logh;
    int limit;
    void rate(int p,int v,bool keep=true){
        if(rating[p]==v)return;
        if(keep)logh.emplace_back(p,rating[p]);
        auto&h=hard[k(p)];
        if(!v)h.del(p);
        else if(!rating[p])h.add(p);
        h.total+=v-rating[p];rating[p]=v;
    }
    void back(){
        for(auto i=logh.rbegin();i!=logh.rend();i++)rate(i->first,i->second,false);
        logh.clear();undo();
    }
    void update(int p){
        while(need[p]){
            if(!more(p,limit,true,true)){
                rate(p,avail<=limit?need[p]:0);
                return;
            }
        }
        rate(p,0);
    }
    void move(int u,int a){
        int from=history.size();
        adjust(u,a);
        int l=history.size();
        for(int i=from;i<l;i++){
            int p=history[i].first;
            if(p>=0&&p<n*11)update(p);
        }
        for(int i=l;i<(int)history.size();i++){
            int p=history[i].first;
            if(p>=0&&p<n*11&&rating[p]>need[p])rate(p,need[p]);
        }
    }
    void exact(){
        history.clear();logh.clear();
        for(auto &h:hard)while(!h.site.empty())rate(h.site.back(),0,false);
        for(int l:{1,6,40,300,2500,11*n})fix(l,false);
        for(int a:{0,1})for(int p:hole[a].site){
            more(p,limit,false,false);
            if(avail<=limit)rate(p,need[p],false);
        }
    }
    int cnt(int a){return hole[a].total;}
    int bad(int a){return hard[a].total;}
    int sum(){return cnt(0)+cnt(1);}
    int small(){return bad(0)+bad(1);}
    double score(double w,double z){return small()+w*abs(cnt(0)-cnt(1)+bad(1)-bad(0))/11.+z*sum();}
    int candidate(int a,int avoid,int root=-1){
        if(!cnt(a))return -1;
        if(root<0)root=bad(a)&&pick(12)?hard[a].sample():hole[a].sample();
        int l=pick(3)?6:36;
        more(root,l,false,false);
        int u=-1,c=0;
        auto put=[&](int b){if(can[b]&&b!=avoid&&t[b]!=(a?0:m)&&!pick(++c))u=b;};
        int r=1+pick(min(l,avail));
        for(int i=0;i<r;i++){
            int y=queue[i?pick(min(l,avail)):0];put(y/11);auto&d=inc[y];
            for(int j=0;j<d.n;j++){
                auto f=E[d.list[j]];if(f.v<f.ceiling)put((f.a+f.b-y)/11);
            }
        }
        return u;
    }
    bool step(double heat,double w,double z){
        int a=small()&&pick(13)?(pick(small())>=bad(0)):(cnt(0)<cnt(1));
        if(!cnt(a))a^=1;
        int b=candidate(a,-1);
        if(b<0)return false;
        double old=score(w,z);
        int g=1+pick(pick(3)?3:9);
        while(g-->0){
            int prev=logh.size();move(b,a);a^=1;
            double d=score(w,z)-old;
            if(!g||d<-.4||d>5||(!((cnt(0)-cnt(1)))&&pick(4)))break;
            int p=-1,count=0;
            for(int j=prev;j<(int)logh.size();j++){
                int y=logh[j].first;
                if(k(y)==a&&rating[y]&&!pick(++count))p=y;
            }
            b=candidate(a,b,pick(4)?p:-1);if(b<0)break;
        }
        double d=score(w,z)-old;
        if(d>0&&pick.uniform()>exp(-d/heat)){back();return false;}
        history.clear();logh.clear();return true;
    }
    void search(const string&path,double time,double heat,double w,double z,int cap){
        limit=cap;double start=double(clock())/CLOCKS_PER_SEC;
        for(auto&h:hard)h.resize(n*11);
        rating.assign(n*11,0);
        int best=999999999,good=0,steps=0;
        double next=0,last=-5000;
        for(;;){
            exact();
            double now=double(clock())/CLOCKS_PER_SEC-start;
            if(sum()<best){
                best=sum();
                if(!best)save(path);
                if(now-last>6){save(path+".best");last=now;}
            }
            if(now>=next||now>=time||!sum()){
                cerr<<"layer "<<N<<" m "<<m<<" C "<<C<<" time "<<now<<" it "<<steps<<" good "<<good<<" free "<<cnt(0)<<" "<<cnt(1)<<" short "<<bad(0)<<" "<<bad(1)<<" best "<<best<<endl;
                next=now+5;
            }
            if(!sum()||now>=time)break;
            for(int j=0;j<1200&&sum();j++){
                steps++;good+=step(heat*(1.2-.4*j/1200.),w,z);
                if(!small()&&cnt(0)==cnt(1))break;
            }
        }
    }
};
int main(int argc,char**argv){
    assert(argc>=9);
    Local t;t.N=stoi(argv[1]);t.S=2;t.Z=3;t.m=stoi(argv[2]);t.C=stoi(argv[3]);
    pick.state=argc>9?stoull(argv[9]):335;
    t.init(argv[4],argc>10?stod(argv[10]):.09);
    if(argc>13)t.link(argv[13]);
    t.search(argv[5],stod(argv[6]),stod(argv[7]),argc>11?stod(argv[11]):.68,argc>12?stod(argv[12]):.012,stoi(argv[8]));
}
