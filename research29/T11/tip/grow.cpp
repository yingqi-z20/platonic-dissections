// Extend a partially matched cube by reinstalling the prescribed outside darts.
#define COLLAR_LIBRARY
#include "../collar.cpp"
int main(int argc,char**argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc>=5);
    int label=stoi(argv[1]),v=label%10,old=stoi(argv[2]),n=stoi(argv[3]);
    assert(old>=108&&n>=old);
    ifstream f(argv[4]);assert(f);
    P p{0,1,2,3};do{G.push_back(p);}while(next_permutation(p.begin(),p.end()));
    for(int g=0;g<24;g++){for(int &d:L[g].d)cin>>d;cin>>L[g].a>>L[g].b;}
    Corner c;
    for(int layer=1;layer<=label/10;layer++){
        int h,q;cin>>h>>q;assert(h==layer);
        Corner A[4];for(int j=0;j<4;j++)A[j].read(h,j,q);
        for(int i=0;i<4;i++)for(int j=i+1;j<4;j++){
            int a,b;cin>>a>>b;assert(i==a&&b==j);string&s=table[i][j];s.clear();
            for(int k=0;k<107;k++){string r;cin>>r;assert(r.size()==107*11*3);s+=r;}
        }
        if(layer==label/10)c=A[v];
    }
    auto selected=[&](X x,X y,int g){
        for(int a=0;a<3;a++)if(max(x[a],y[a])>=old){
            int i=(a==0?1:0),j=(a==2?1:2);
            int t=c.offset;for(int b=0;b<3;b++)t+=(c.axis[b+1]-v)*x[b];t=(t%11+11)%11;
            int p=c.physical[g];int r=(min(x[i],106)*107+min(x[j],106))*11+t;
            return table[c.axis[i+1]][c.axis[j+1]][3*r+L[p].a]==char('A'+p);
        }
        assert(false);return false;
    };
    int B=0,arcs=0;
    for(int i=0;i<n;i++)for(int j=0;j<n;j++)for(int k=0;k<n;k++){
        X x={i,j,k};bool inside=hi(x)<old;
        char q[3]={'?','?','?'};
        if(inside){
            f>>q[0];assert(f);
            if(q[0]=='.'){cout<<'.';B++;continue;}
            f>>q[1]>>q[2];assert(f);
        }
        int t=0;
        if(hi(x)>=old-3)for(int g=0;g<24;g++){
            X y=c.image(x,g);if(lo(y)<0||(inside&&hi(y)<old))continue;
            if(!selected(x,y,g))continue;
            int p=c.physical[g];int a=L[p].a;
            assert(q[a]=='?');t++;
            if(hi(y)<n)q[a]=char('A'+p);
        }
        if(!inside&&!t){cout<<'.';B++;continue;}
        if(!inside)assert(t==3);
        for(char z:q){cout<<z;arcs+=z!='?';}
    }
    char z;assert(!(f>>z));cout<<"\n";
    cerr<<"extended "<<old<<" to "<<n<<" B "<<B<<" edges "<<arcs<<"\n";
}
