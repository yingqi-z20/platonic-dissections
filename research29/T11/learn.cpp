// Incremental matching oracle. Emits necessary Hall clauses for blocked slots.
#define ANCHOR_LIBRARY
#include "anchor.cpp"
struct Learn:Anchor{
    vector<int> clauses,points,changes_seen,adjacent;
    int radius;
    bool movable(int u){return V[u].fixed<0&&N-V[u].x[v]<=radius;}
    // For each deficient alternating tree, either a left position is
    // deactivated, or one more right neighbor must be activated.
    void emit(int p,int limit){
        int k=side(p),n=reach(p,limit,false);
        if(n>limit)return;
        vector<int> c;
        auto push=[&](int u){
            if(V[u].type==k&&movable(u))c.push_back(k?-u-1:u+1);
        };
        for(int i=0;i<n;i++){
            int q=que[i];push(q/11);
            for(int j=0;j<deg(q);j++){
                int b=neighbor(q,j);
                if(b<0)continue;
                if(freep(b))return; // stale tree, augment later
                if(mate[b]==OFF)push(b/11);
            }
        }
        sort(c.begin(),c.end());c.erase(unique(c.begin(),c.end()),c.end());
        if(c.empty())return;
        clauses.push_back(p);clauses.push_back(k);
        clauses.push_back(n);clauses.push_back(N-V[p/11].x[v]);
        for(int x:c)clauses.push_back(x);
        clauses.push_back(0);
    }
    void collect(int limit){
        refresh(limit);clauses.clear();
        for(int k=0;k<2;k++)for(int p:hard[k])emit(p,limit);
    }
    void pivot(int layer,int n){
        points.clear();
        if(layer==1||layer==0){
            int k=layer;
            rolltag();
            vector<int> q=holes[k];for(int p:q)tag[p]=stamp;
            for(int i=0;i<int(q.size())&&i<n;i++){
                int p=q[i];
                for(int j=0;j<deg(p);j++){
                    int b=neighbor(p,j);
                    if(b<0)continue;
                    int a=mate[b];if(a<0||tag[a]==stamp)continue;
                    tag[a]=stamp;q.push_back(a);
                }
            }
            for(int p:q)if(movable(p/11))points.push_back(p/11+1);
        }
    }
    int setbits(int*a,int n){
        for(int j=0;j<n;j++){
            int u=abs(a[j])-1,t=(a[j]>0);
            if(V[u].type==t)continue;
            assert(movable(u));
            change(u);changes_seen.push_back(u);
        }
        return changes_seen.size();
    }
    void forget(){
        undo();for(int u:changes_seen)V[u].type^=1;changes_seen.clear();
    }
    void savebits(){commit();changes_seen.clear();}
};
Learn L;
extern "C"{
void initL(int n,int v,int r,const char*file,int radius,int limit,const char*inner,int seed){
    rnd.x=seed;L.load(n,v,r,file);L.radius=radius;L.cap=limit;
    if(*inner)L.install(inner,-1,-1);
    L.global(10);
}
int countsL(int i){
    if(i<2)return L.count(i);
    if(i<4)return L.h(i-2);
    return L.M;
}
int slotL(int p,int *dst){
    int n=0;
    for(int j=0;j<L.deg(p);j++){
        int b=L.neighbor(p,j);
        if(b>=0&&(L.V[b/11].fixed<0||L.V[b/11].type==L.side(b)))dst[n++]=b;
    }
    return n;
}
int movableL(int u){return L.movable(u);}
int mateL(int p){return L.mate[p];}
int idxL(int i,int j,int k){
    X x{};x[L.v]=L.N-i-j-k;x[L.axis[0]]=i;x[L.axis[1]]=j;x[L.axis[2]]=k;
    return L.index(x);
}
int scanL(int*data,int limit,int radius,int capacity){
    for(int k=0;k<2;k++)for(int i=L.count(k)-1;i>=0;i--){
        int p=L.holes[k][i];
        if(L.N-L.V[p/11].x[L.v]<=radius+10)L.reach(p,limit,true);
    }
    int size=0;
    for(int k=0;k<2;k++)for(int p:L.hard[k]){
        int n=L.reach(p,limit,false);if(n>limit)continue;
        if(L.N-L.V[p/11].x[L.v]>radius)continue;
        if(size+2+n>capacity)return -1;
        data[size++]=n;for(int i=0;i<n;i++)data[size++]=L.que[i];
    }
    return size;
}
int trialL(int*data,int limit,int capacity){
    L.clauses.clear();
    for(auto [p,old]:L.logH)if(!old&&L.hardpos[p]>=0)L.emit(p,limit);
    int size=L.clauses.size();if(size>capacity)return -1;
    copy(L.clauses.begin(),L.clauses.end(),data);return size;
}
int fillL(int*data,int limit){
    L.collect(limit);copy(L.clauses.begin(),L.clauses.end(),data);return L.clauses.size();
}
int colorL(int v){return L.V[v-1].type;}
int locL(int v){return L.N-L.V[v-1].x[L.v];}
int pivotL(int k,int n,int*dst){
    L.pivot(k,n);copy(L.points.begin(),L.points.end(),dst);return L.points.size();
}
int applyL(int*data,int n){return L.setbits(data,n);}
void resetL(){L.forget();}
void commitL(){L.savebits();}
void rematchL(int n){L.global(n);}
void saveL(const char*f){L.dump(f);L.status(f,4000);}
}
