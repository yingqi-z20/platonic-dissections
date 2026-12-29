#include "../certificate/probe.hpp"
#include <fstream>
U grp[3];
U diff(U m,int a){
    U x=0;
    for(;m;m&=m-1)x|=bit(pr[a][top(m)]);
    return x;
}
bool clique(U bans,U available,int k){
    if(!k)return true;
    for(;pop(available)>=k;){
        int g=top(available);available&=available-1;
        if(clique(bans,available&~diff(bans,g),k-1))return true;
    }
    return false;
}
int main(int argc,char**argv){
    init();
    for(int i=0;i<48;i++){
        auto x=G[i];
        bool plus=x[0]*x[1]*x[2]>0;
        bool cyc=abs(x[0])%3+1==abs(x[1]);
        if(plus==cyc)grp[0]|=bit(i);
        if(plus)grp[1]|=bit(i);
        if(cyc)grp[2]|=bit(i);
    }
    map<U,int> masks;
    for(int j=1;j<=3;j++){
        ifstream f(argv[j]);
        int T[8]{};
        U m,d;int k,r;
        while(f>>m>>d>>k>>r){
            int a=0;
            for(int t=0;t<3;t++)if(clique(d,grp[t]&~d&~1ULL,pop(m)-1))a|=1<<t;
            masks[m]=a;T[a]++;
        }
        cerr<<argv[j];for(int i:T)cerr<<" "<<i;cerr<<endl;
    }
    int n=0;
    U a,b,c;int u;
    while(cin>>a>>b>>c>>u)if(!(masks.at(a)&masks.at(b)&masks.at(c))){
        cout<<a<<" "<<b<<" "<<c<<" "<<u<<"\n";
        n++;
    }
    cerr<<"left "<<n<<endl;
}
