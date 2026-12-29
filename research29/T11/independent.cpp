// A-complete packings form a hereditary system if we keep pinned positions.
#define STRATA_LIBRARY
#include "strata.cpp"
struct Family:Strata{
    vector<pair<int,int>> lock;
    vector<int> touched,score,when;
    int turn=0,saveBest=1e9;
    void protect(int radius,int width){
        for(int u=0;u<M;u++){
            auto x=point(u);
            if(rad(x)>radius){
                if(width<0){if(lo(x)>=-width)continue;}
                else if(int(x[0]<width)+int(x[1]<width)+int(x[2]<width)<2)continue;
            }
            V[u].fixed=V[u].type;
            if(!V[u].type)continue;
            for(int p=11*u+3;p<11*u+11;p++){
                if(mate[p]==OFF)continue;
                assert(mate[p]>=0);int a=mate[p];
                lock.emplace_back(p,a);V[a/11].fixed=0;
                mask[u]|=1<<(p%11);mask[a/11]|=1<<(a%11);
                mate[p]=mate[a]=OFF;
            }
        }
    }
    void saveC(const string&f){
        for(auto [p,q]:lock){assert(mate[p]==OFF&&mate[q]==OFF);mate[p]=q;mate[q]=p;}
        output(f);
        for(auto [p,q]:lock)mate[p]=mate[q]=OFF;
    }
    void erase(int u){
        assert(!V[u].type&&V[u].fixed<0);
        V[u].type=1;
        for(int p=u*11;p<u*11+3;p++){
            assert(mate[p]!=OFF);
            if(mate[p]>=0)set(mate[p],-2);
            set(p,OFF);
        }
        for(int b=u*11+3;b<u*11+11;b++){assert(mate[b]==OFF);set(b,-2);}
    }
    void tryall(int n){
        for(int j=count(0)-1;j>=0;j--)reach(holes[0][j],n,true);
    }
    void maploss(int root,int maxsize,int avoid){
        int n=reach(root,maxsize,false);
        if(n>maxsize)n=maxsize;
        turn++;
        auto note=[&](int u){
            if(V[u].fixed>=0||u==avoid||V[u].type||when[u]==turn)return;
            when[u]=turn;if(score[u]++==0)touched.push_back(u);
        };
        for(int i=0;i<n;i++){
            int a=que[i];note(a/11);
            for(int j=0;j<8;j++){
                int b=neighbor(a,j);
                if(b>=0&&mate[b]==OFF)note(b/11);
            }
        }
    }
    void resetlists(){
        for(int u:touched)score[u]=0;
        touched.clear();
    }
    void setup(int radius,int width){
        score.resize(M);when.resize(M);
        protect(radius,width);cap=38;global(12);
        int nd=0;
        while(count(0)){
            int old=count(0);resetlists();
            for(int p:holes[0])maploss(p,8,-1);
            int best=-1,v=-1,num=0;
            for(int u:touched){
                int weight=score[u]*10;
                for(int p=11*u;p<11*u+3;p++)if(freep(p))weight++;
                if(weight>best){best=weight;v=u;num=1;}
                else if(weight==best&&rnd(++num)==0)v=u;
            }
            if(v<0){
                int root=holes[0].back();maploss(root,30000,-1);
                if(touched.empty()){
                    auto x=point(root/11);
                    cerr<<"locked "<<x[0]<<" "<<x[1]<<" "<<x[2]<<" slot "<<root%11<<"\n";
                    throw runtime_error("locked unsatisfied A");
                }
                v=touched.front();
            }
            erase(v);nd++;commit();
            for(int j=0;j<11;j++){
                int b=j<3?-1:11*v+j;
                if(b>=0&&freep(b)&&count(0))reach(b,150,true);
            }
            commit();
            if(count(0)>=old||nd%160==0){tryall(100);commit();}
            if(nd>40000)throw runtime_error("slow cover");
        }
        assert(count(1)%11==0);
        cerr<<"A-complete after "<<nd<<" removals, target deficit "<<count(1)/11<<" locked pairs "<<lock.size()<<"\n";
    }
    void mark(){
        assert(!count(0));
        label.assign(11*M,0);
        labelcut(1);
        for(auto&g:wanted)for(auto&s:g)s.clear();
        for(int u=0;u<M;u++)if(V[u].type==1&&V[u].fixed<0)wanted[1][value(u)].push_back(u);
        cerr<<"loss";
        for(auto&s:wanted[1])cerr<<" "<<s.size();
        cerr<<"\n";
    }
    int swapone(int u,int limit,bool switchOk){
        if(!V[u].type||V[u].fixed>=0)return -1;
        assert(!count(0));int begin=count(1);
        cap=limit;change(u);
        if(count(0)&&count(0)<=4&&limit>=120)tryall(min(limit*6,18000));
        if(!count(0)){
            assert(count(1)==begin-11);commit();return 1;
        }
        if(count(0)<=5&&switchOk){
            resetlists();
            for(int p:holes[0])maploss(p,12,u);
            int ml=logM.size(),hl=logH.size();
            for(int t=0;t<4&&!touched.empty();t++){
                int best=0,index=-1,num=0;
                for(int i=0;i<int(touched.size());i++){
                    int v=touched[i];int val=score[v];
                    if(val>best){best=val;num=1;index=i;}
                    else if(val==best&&rnd(++num)==0)index=i;
                }
                int v=touched[index];touched[index]=touched.back();touched.pop_back();score[v]=0;
                if(best+1<count(0))break;
                erase(v);tryall(min(1000,limit*3));
                if(!count(0)){
                    assert(count(1)==begin);commit();return 0;
                }
                rollback(ml,hl);V[v].type=0;
            }
        }
        undo();V[u].type=1;return -1;
    }
    void runI(const string&path,int secs,int radius,int width,int level){
        double t0=sec();setup(radius,width);
        saveC(path+".init");
        int steps=0,gain=0,even=0;double msg=0;
        auto deadline=[&](){return secs>=0&&sec()-t0>=secs;};
        for(int epoch=0;;epoch++){
            if(count(1)<saveBest){saveBest=count(1);if(secs>=0)saveC(path+".best");}
            cerr<<"epoch "<<epoch<<" t "<<sec()-t0<<" steps "<<steps<<" gain "<<gain<<" swap "<<even<<" rem "<<count(1)/11<<"\n";
            if(deadline()||(secs<0 && epoch>=-secs)||!count(1))break;
            mark();
            for(int l=0;l<=level&&count(1);l++){
                auto &pool=wanted[1][l];
                int subs=l==0?pool.size():min<int>(pool.size(),l==1?3600:1300);
                for(int j=int(pool.size())-1;j>=0&&subs-->0&&count(1);j--){
                    swap(pool[j],pool[rnd(j+1)]);
                    int limit=l==0?900:l==1?60:30;
                    int ans=swapone(pool[j],limit,l||epoch%3==2);
                    gain+=ans==1;even+=ans==0;steps++;
                    if(steps%128==0&&sec()-t0>=msg){
                        cerr<<"iter "<<steps<<" t "<<sec()-t0<<" level "<<l<<" gain "<<gain<<" swap "<<even<<" rem "<<count(1)/11<<"\n";
                        msg=sec()-t0+4;
                        if(deadline())break;
                    }
                }
                if(deadline())break;
            }
            if(secs>=0)saveC(path+".last");
        }
        if(secs<0)saveC(path+".best");
    }
};
#ifndef FAMILY_LIBRARY
int main(int argc,char**argv){
    assert(argc>=5);cin.tie(nullptr);ios::sync_with_stdio(false);
    Family f;
    f.build(stoi(argv[1]),argv[2]);
    f.runI(argv[3],stoi(argv[4]),argc>5?stoi(argv[5]):0,argc>6?stoi(argv[6]):2,argc>7?stoi(argv[7]):2);
}
#endif
