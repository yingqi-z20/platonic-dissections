// Monotone Hall clauses, dynamic separation and local search.
#define LIBRARY
#include "match.cpp"
#include <unordered_set>
struct Clause{
    int first,len,sat,k,idx;
};
struct Cut:Graph{
    vector<int> lits;
    vector<Clause> clauses;
    vector<vector<int>> occ;
    vector<int> assignment,unsat[2],ix;
    unordered_set<uint64_t> keys;
    int diff=0,limit=80,targetB;
    void change(int c,int inc){
        auto &cl=clauses[c];auto &vec=unsat[cl.k];
        if(cl.sat==0){
            int pos=cl.idx;
            vec[pos]=vec.back();clauses[vec[pos]].idx=pos;vec.pop_back();
        }
        cl.sat+=inc;
        if(cl.sat==0){cl.idx=vec.size();vec.push_back(c);}
    }
    int add(int k,vector<int>& vs){
        sort(vs.begin(),vs.end());vs.erase(unique(vs.begin(),vs.end()),vs.end());
        if(vs.empty()){cerr<<"INCONSISTENT";exit(3);}
        uint64_t hash=k+13;
        for(int u:vs) hash=(hash^(u+1))*0x9e3779b185ebca87ULL;
        if(!keys.insert(hash).second)return 0;
        int i=clauses.size();
        Clause cl{int(lits.size()),int(vs.size()),0,k,-1};
        for(int u:vs){
            occ[u].push_back(i);lits.push_back(u);
            cl.sat+=assignment[u]!=k;
        }
        if(cl.sat==0){cl.idx=unsat[k].size();unsat[k].push_back(i);}
        clauses.push_back(cl);
        return 1;
    }
    void init(){
        occ.resize(V.size());ix.resize(V.size());
        for(auto &v:V)assignment.push_back(v.type);
        diff=(count(1)-count(0))/11;
        targetB=accumulate(assignment.begin(),assignment.end(),-diff);
        vector<int> vs;
        for(int p=0;p<(int)adj.size();p++){
            int k=side(p),u=p/11;
            if((V[u].mask>>(p%11)&1) || V[u].fixed==1-k)continue;
            vs.clear();if(V[u].fixed<0)vs.push_back(u);
            bool sat=false;
            for(int j=0;j<adj[p].n;j++){
                int v=adj[p].dst[j]/11;
                if(V[v].fixed<0)vs.push_back(v);
                if(V[v].fixed==1-k)sat=true;
            }
            if(!sat)add(k,vs);
        }
    }
    void toggle(int u){
        int k=assignment[u];assignment[u]^=1;
        diff+=1-2*k;
        for(int c:occ[u])change(c,clauses[c].k==k?1:-1);
    }
    inline int cost(int u){
        int k=assignment[u],ans=0;
        for(int c:occ[u]){
            const auto &cl=clauses[c];
            ans+=(cl.k!=k&&cl.sat==1)-(cl.sat==0);
        }
        return ans;
    }
    int separate(int k,int p){
        q[0]=p;seen[p]=++nr;int tail=1;
        vector<int> vs;
        for(int i=0;i<tail;i++){
            if(tail>limit)return 0;
            int a=q[i];if(V[a/11].fixed<0)vs.push_back(a/11);
            auto &s=adj[a];
            for(int j=0;j<s.n;j++){
                int b=s.dst[j],v=mate[b];
                if(v==OFF){
                    if(V[b/11].fixed<0)vs.push_back(b/11);
                }else if(v>=0 && seen[v]!=nr){
                    seen[v]=nr;q[tail++]=v;
                }else if(v==FREE)return 0;
            }
        }
        return add(k,vs);
    }
    void sync(){
        for(int i=0;i<int(V.size());i++)if(V[i].type!=assignment[i])flip(i,12);
        repair(100000000);
        assert(count(1)-count(0)==11*diff);
    }
    int nbad(){return unsat[0].size()+unsat[1].size();}
    int newcuts[2];
    void sep(){
        for(int k=0;k<2;k++){
            newcuts[k]=0;
            for(int p:holes[k].a)newcuts[k]+=separate(k,p);
        }
    }
    int choose(double weight,double beta,int options){
        int k=diff>0;
        int c=-1;
        if(nbad() && (!diff || rnd(5))){
            int j=rnd(nbad());
            if(j<(int)unsat[0].size()){k=0;c=unsat[0][j];}
            else {k=1;c=unsat[1][j-unsat[0].size()];}
        }
        int n=c==-1?options:clauses[c].len;
        int u=-1;double sum=0;
        for(int i=0;i<n;i++){
            int v=c==-1?rnd(V.size()):lits[clauses[c].first+i];
            if(V[v].fixed>=0||assignment[v]!=k)continue;
            double val=cost(v);
            double prob=exp(-beta*val);
            sum+=prob;
            if(rnd.uniform()*sum<prob)u=v;
        }
        return u;
    }
    void search(double sec,double wt,double beta,int gap,int ncand){
        init();
        double t0=double(clock())/CLOCKS_PER_SEC,next=0;
        int best=10000000,clbest=1000000,epoch=0,steps=0;
        vector<int> near;
        for(;;){
            sync();sep();epoch++;
            if(score()<best){best=score();save(prefix+".best");}
            if(!best){save(prefix+".sol");cerr<<"solved "<<epoch<<"\n";break;}
            double now=double(clock())/CLOCKS_PER_SEC-t0;
            if(now>=next){
                cerr<<now<<" epoch "<<epoch<<" steps "<<steps<<" actual "<<count(0)<<" "<<count(1)<<" best "<<best<<" clauses "<<clauses.size()<<" add "<<newcuts[0]<<" "<<newcuts[1]<<" un "<<unsat[0].size()<<" "<<unsat[1].size()<<" diff "<<diff<<"\n";
                next=now+min(5.,max(0.25,sec/15));
            }
            if(now>sec)break;
            vector<int> history;
            double emin=1e18;
            int pos=0,moves=max(gap,int(nbad()+abs(diff))*5);
            for(int it=0;it<moves*4;it++){
                if(diff==0 && nbad()==0)break;
                int u=choose(wt,beta,ncand);
                if(u<0)continue;
                toggle(u);
                history.push_back(u);steps++;
                double eval=nbad()+abs(diff)*wt;
                if(eval<=emin){emin=eval;pos=history.size();}
                if(it>=moves && (int)history.size()-pos>=gap/4)break;
            }
            for(int i=history.size()-1;i>=pos;i--)toggle(history[i]);
        }
    }
};
int main(int argc,char **argv){
    if(argc<4){cerr<<"cuts input prefix seconds [seed wt beta gap ncand resume]\n";return 2;}
    rnd.x=argc>4?atoll(argv[4]):1;
    Cut g;g.prefix=argv[2];g.read(argv[1],argc>9?argv[9]:"");
    g.search(atof(argv[3]),argc>5?atof(argv[5]):2.,argc>6?atof(argv[6]):2.1,argc>7?atoi(argv[7]):300,argc>8?atoi(argv[8]):45);
}
