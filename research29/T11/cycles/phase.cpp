// Enumerate bounded-period quotient types. This is an exploratory filter.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using W=unsigned long long;
using P=array<int,4>;
int p=22,s=2,z=3;
P w;vector<P> G;
int A[24],B[24],E[3][8],D[24];
W flag[48];int L[3][8],R[8][3];
long long stat[10]{};
void test(W f){
    W full=(W(1)<<p)-1;
    for(W r=f;r;r&=r-1){
        int u=__builtin_ctzll(r);
        if(((f>>u)|((f<<(p-u))&full))<f)return;
    }
    stat[0]++;
    int m=0,fa=0,fb=0;
#ifdef RELAX
    int defects=0;
#endif
    for(int k=0;k<8;k++){
        W a=~flag[R[k][0]],b=~flag[R[k][1]],c=~flag[R[k][2]];
#ifdef RELAX
        if(f&~(a|b|c))return;
        defects+=__builtin_popcountll(f&~((a&b)|(b&c)|(a&c)));
#else
        if(f&~((a&b)|(b&c)|(a&c)))return;
#endif
        fa+=__builtin_popcountll(full&~(a|b|c));
    }
    stat[1]++;
    for(int j=0;j<3;j++){
        W first=0,more=0;
        for(int h=0;h<8;h++){
            W v=flag[L[j][h]];
            more|=first&v;first|=v;
            m+=__builtin_popcountll(v&~f&full);
        }
#ifdef RELAX
        if((full^f)&~first)return;
        defects+=__builtin_popcountll((full^f)&~more);
        if(defects>RELAX)return;
#else
        if((full^f)&~more)return;
#endif
        fb+=__builtin_popcountll(full&~first);
    }
    stat[2]++;
    if(!fa)stat[3]++;
    if(!fb)stat[4]++;
    if(!fa&&!fb)stat[5]++;
    cout<<s<<" "<<z<<" "<<p<<" "<<w[2]<<" "<<w[3]<<" "<<f<<" "<<m<<" "<<fa<<" "<<fb<<"\n";
}
void rec(int u,int k,W f){
    if(!k){
        for(int i=0;i<p;i++)flag[i]=((f>>i)|(f<<(p-i)))&((W(1)<<p)-1);
        test(f);return;
    }
    for(int i=u;i<=p-k;i++)rec(i+1,k-1,f|(W(1)<<i));
}
void run(P x){
    w=x;
    P v{-2*s-z,s,s,z};
    for(int j=0;j<24;j++){
        int d=0;for(int i=0;i<4;i++)d+=x[i]*v[G[j][i]];
        D[j]=(d%p+p)%p;
        L[A[j]][B[j]]=D[j];R[B[j]][A[j]]=(p-D[j])%p;
    }
    rec(1,3*p/11-1,1);
}
int main(int argc,char**argv){
    if(argc>=2)p=stoi(argv[1]);if(argc>=3)s=stoi(argv[2]);if(argc>=4)z=stoi(argv[3]);
    assert(p==11||p==22||p==33);
    P x{0,1,2,3};do{G.push_back(x);}while(next_permutation(x.begin(),x.end()));
    for(int i=0;i<24;i++){
        auto g=G[i];int r=0;
        for(int j=0;j<4;j++)for(int k=j+1;k<4;k++)r^=g[j]>g[k];
        A[i]=find(g.begin(),g.end(),g[0]^2)-g.begin()-1;
        B[i]=2*(find(g.begin(),g.end(),1)-g.begin())+r;E[A[i]][B[i]]=i;
    }
    if(argc==6){run({0,1,stoi(argv[4]),stoi(argv[5])});}
    else for(int a=0;a<p;a++)for(int b=a;b<p;b++){
#ifdef DISTINCT
        if(p==22&&(a%2||!(b%2)))continue;
        if(p==11&&a>=b)continue;
        if(a%11<2||b%11<2||a%11==b%11)continue;
#endif
        run({0,1,a,b});
    }
    for(auto q:stat)cerr<<q<<" ";cerr<<endl;
}
