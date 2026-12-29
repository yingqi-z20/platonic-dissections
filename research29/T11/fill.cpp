// First fill forced A positions, then extend from the nearest compatible edge.
#define COLLAR_LIBRARY
#include "collar.cpp"
struct Fill:Corner{
    vector<signed char> preference,seed;
    vector<int> inverse;
    void choose(){
        preference.resize(M);seed.resize(3*M,-1);
        int back[24];for(int g=0;g<24;g++)back[physical[g]]=g;
        for(int u=0;u<M;u++){
            X x=point(u);
            int best=longaxis(x);
            int i=best==0?1:0,j=best==2?1:2;
            int c=offset;for(int t=0;t<3;t++)c+=(axis[t+1]-v)*x[t];c=(c%11+11)%11;
            auto &T=table[axis[i+1]][axis[j+1]];
            int p=((min(x[i],106)*107+min(x[j],106))*11+c)*3;
            preference[u]=type[u]>=0?type[u]:int(T[p]=='.');
            if(T[p]!='.')for(int h=0;h<3;h++){
                int g=back[T[p+h]-65];
                seed[3*u+L[g].a]=g;
            }
        }
    }
    bool search(int p,int cap,bool flexible){
        ++stamp;int n=1;queueA[0]=p;parent[p]=-1;tag[p]=stamp;
        for(int k=0;k<n&&k<cap;k++){
            int a=queueA[k];X x=point(a/3);
            for(int j=-1;j<8;j++){
                int g=j==-1?seed[a]:ab[a%3][j];
                if(g<0||(j!=-1&&g==seed[a]))continue;
                X y=image(x,g);int z=id(y),bb=L[g].b;
                if(z<0||lo(y)<2||type[z]==0||fixed[11*z+bb]>=0)continue;
                if(!flexible&&!preference[z])continue;
                int b=8*z+bb-3,t=assigned[b];
                if(t<0){
                    preference[z]=1;
                    while(a>=0){
                        inverse[a]=b;assigned[b]=a;
                        b=prevslot[a];a=parent[a];
                    }
                    return true;
                }
                if(tag[t]!=stamp){
                    tag[t]=stamp;parent[t]=a;prevslot[t]=b;queueA[n++]=t;
                }
            }
        }
        return false;
    }
    void complete(string fn,int maxcap){
        setup();choose();
        fill(assigned,assigned+8*M,-1);inverse.assign(3*M,-1);
        vector<int> todo,left;
        auto collect=[&](bool shell){
            for(int u=0;u<M;u++){
                X x=point(u);
                if(preference[u]||shell!=(lo(x)<2))continue;
                for(int a=0;a<3;a++)if(fixed[u*11+a]<0)todo.push_back(3*u+a);
            }
        };
        auto pass=[&](int cap,bool flexible=false){
            left.clear();
            for(int p:todo)if(!search(p,cap,flexible))left.push_back(p);
            todo.swap(left);
        };
        collect(true);
        pass(1);pass(100);
        int extra=todo.size();
        pass(3*M,true);assert(todo.empty());
        collect(false);pass(1);pass(8);pass(maxcap);
        int A=0,B=0;
        for(int b=0;b<8*M;b++)if(assigned[b]>=0){
            int p=assigned[b];int g=ab[p%3][b%8];
            X y=image(point(p/3),g);assert(id(y)==b/8&&inverse[p]==b);
            assert(fixed[p/3*11+p%3]<0&&fixed[b/8*11+b%8+3]<0);
            install(p/3,b/8,g);
        }
        for(int u=0;u<M;u++){
            for(int j=0;j<11;j++)if(preference[u]==int(j>=3)&&fixed[11*u+j]<0){
                if(j>=3)B++;else A++;
            }
            if(type[u]<0)type[u]=preference[u];else assert(type[u]==preference[u]);
        }
        assert(A==int(todo.size()));
        cout<<h<<" "<<v<<" added B <= "<<extra<<" deficits "<<A<<" "<<B<<" gaps "<<8*A+3*B<<"\n"<<flush;
        emit(fn);
    }
};
int main(int argc,char**argv){
    assert(argc>=2);ios::sync_with_stdio(false);cin.tie(nullptr);
    P p{0,1,2,3};
    do{G.push_back(p);}while(next_permutation(p.begin(),p.end()));
    for(int g=0;g<24;g++){
        auto &s=L[g];for(int&n:s.d)cin>>n;cin>>s.a>>s.b;
        ab[s.a][s.b-3]=g;
    }
    for(int layer=1;layer<=3;layer++){
        int h,q;cin>>h>>q;assert(h==layer);
        Fill A[4];for(int j=0;j<4;j++)A[j].read(h,j,q);
        for(int i=0;i<4;i++)for(int j=i+1;j<4;j++){
            int a,b;cin>>a>>b;assert(i==a&&b==j);string &s=table[i][j];s.clear();
            for(int k=0;k<107;k++){string r;cin>>r;assert(r.size()==107*11*3);s+=r;}
        }
        for(auto &a:A)a.complete(string(argv[1])+to_string(h)+to_string(a.v),argc>2?stoi(argv[2]):150);
    }
}
