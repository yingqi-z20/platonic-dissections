// Any location whose possible partners can leave the box is optional.
// Verify an explicit Hall set directly after rerouting, ignoring all masks.
#define TIP_LIBRARY
#include "take.cpp"
struct Bounds:Outlets {
    ofstream record;
    bool required(int p){
        auto x=point(p/11);
        return hi(x)<K-(side(p)?7:3);
    }
    void release(){
        for(int u=0;u<M;u++){
            assert(V[u].type==tag0[u]);
            for(int i=0;i<11;i++){
                int p=11*u+i;
                if(V[u].type==side(p)&&mate[p]==OFF)addfree(p);
            }
        }
        socket.resize(11*M,0);
        for(int p=0;p<11*M;p++)socket[p]=!required(p);
        if(que.size()<mate.size()){que.resize(mate.size());par.resize(que.size());}
        for(int a=0;a<11*M;a++)if(mate[a]>=0)assert(mate[mate[a]]==a);
    }
    void certify(int k){
        // Do not include vertices reached through a possibly omitted position.
        // Record only the slots and the entire union of their candidate neighbors.
        rolltag();int m=0;
        for(int a:holes[k])if(!socket[a])que[m++]=a,tag[a]=stamp;
        int roots=m,N=0,Nall=0;
        vector<unsigned char> mass(M,0);
        for(int i=0;i<m;i++){
            int a=que[i];assert(required(a)&&V[a/11].type==k);
            mass[a/11]++;
            for(int j=0;j<deg(a);j++){
                int b=neighbor(a,j);if(b<0||tag[b]==stamp)continue;
                tag[b]=stamp;Nall++;
                if(V[b/11].type==k){mass[b/11]++;continue;}
                N++;int c=mate[b];assert(c>=0&&required(c));
                if(tag[c]!=stamp)que[m++]=c,tag[c]=stamp;
            }
        }
        assert(m-N==roots);
        if(record.is_open()){
            record<<k<<" "<<m<<" "<<N<<" "<<Nall<<" "<<roots<<"\n";
            for(int j=0;j<m;j++)record<<que[j]<<"\n";
            assert(record);
        }
        int cnt[12]={};for(unsigned q:mass)if(q){assert(q<=11);cnt[q]++;}
        int d=roots,t=0;
        for(int i=11;i&&d>0;i--){
            int w=min(cnt[i],(d+i-1)/i);t+=w;d-=i*w;
        }
        assert(d<=0);
        cout<<"side "<<k<<" S "<<m<<" available "<<N<<" all "<<Nall<<" deficit "<<roots<<" changes "<<t<<" mass";
        for(int i=1;i<=11;i++)cout<<" "<<cnt[i];cout<<endl;
    }
    int forward(int k){
        rolltag();int n=0;
        for(auto p:holes[k])if(!socket[p]){tag[p]=stamp;que[n]=p;par[n++]=-1;}
        int r=0;
        for(int i=0;i<n;i++){
            int a=que[i];if(a<0)continue;
            for(int j=0;j<deg(a);j++){
                int b=neighbor(a,j);if(b<0||mate[b]==OFF)continue;
                int c=mate[b];if(c>=0&&tag[c]==stamp)continue;
                if(c>=0&&!socket[c]){tag[c]=stamp;que[n]=c;par[n++]=i;continue;}
                int s=i;while(s>=0&&que[s]>=0)s=par[s];if(s>=0)break;
                if(c<OFF)delfree(b);else {addfree(c);tag[c]=stamp;}
                for(int l=i;l>=0;l=par[l]){
                    int u=que[l],old=mate[u];
                    if(freep(u))delfree(u);
                    mate[u]=b;mate[b]=u;b=old;que[l]=-1;
                }
                r++;break;
            }
        }
        return r;
    }
    void test(){
        release();
        for(int k=0;k<2;k++){
            while(forward(k)){}
            certify(k);
        }
    }
};
int main(int argc,char**argv){
    assert(argc==3||argc==4);ios::sync_with_stdio(false);cin.tie(nullptr);
    Bounds t;if(argc==4){t.record.open(argv[3]);assert(t.record);}t.build(stoi(argv[1]),argv[2]);t.test();
}
