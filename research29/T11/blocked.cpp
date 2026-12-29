// Necessary changes of type in any perfect completion of these integer layers.
// No assumption that any matching, even the prescribed inter-cube data, stays fixed.
#include <algorithm>
#include <array>
#include <cassert>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error "enable assertions"
#endif
constexpr int K=108,M=K*K*K;
using P=array<int,4>;
struct Star{int n=0;array<int,9> sites{};};
struct Change{P delta;int slot;};
bool b[M],touched[M];
vector<Change> moves[11];
int main(int argc,char**argv){
    assert(argc==2);ios::sync_with_stdio(false);
    P u{0,1,2,3},v{-7,2,2,3};
    do{
        P d{};int par=0,a=-1,r=-1;
        for(int i=0;i<4;i++){
            d[i]=v[u[i]];
            for(int j=0;j<i;j++)par^=u[j]>u[i];
            if(u[i]==(u[0]^2))a=i-1;
            if(u[i]==1)r=i;
        }
        int c=2*r+par+3;
        moves[a].push_back({d,c});
        for(auto&z:d)z=-z;
        moves[c].push_back({d,a});
    }while(next_permutation(u.begin(),u.end()));
    int tot[2]={};
    for(int ell=1;ell<=3;ell++)for(int peak=0;peak<4;peak++){
        ifstream in(argv[1]+to_string(ell)+to_string(peak));assert(in);
        char ch;
        for(int i=0;i<M;i++){in>>ch;b[i]=ch=='.';if(!b[i])in>>ch>>ch;assert(in);}
        assert(!(in>>ch));
        vector<Star> stars;
        for(int i=0;i<M;i++){
            for(int j=b[i]?3:0;j<(b[i]?11:3);j++){
                Star a;a.sites[a.n++]=i;
                for(auto mv:moves[j]){
                    int idx=0,k=0;
                    int y[3]={i/(K*K),i/K%K,i%K};
                    bool legal=true,away=false;
                    for(int z=0;z<4;z++)if(z!=peak){
                        int r=y[k++]+mv.delta[z];
                        if(r<(b[i]?0:2))legal=false;
                        if(r>=K)away=true;
                        idx=idx*K+r;
                    }
                    if(!legal)continue;
                    if(away||b[idx]!=b[i]){a.n=0;break;}
                    a.sites[a.n++]=idx;
                }
                if(a.n){
                    sort(a.sites.begin()+1,a.sites.begin()+a.n);
                    a.n=unique(a.sites.begin()+1,a.sites.begin()+a.n)-a.sites.begin();
                    stars.push_back(a);
                }
            }
        }
        stable_sort(stars.begin(),stars.end(),[](auto&x,auto&y){return x.n<y.n;});
        int ct[2]={},all[2]={};fill(touched,touched+M,false);
        for(auto&g:stars){
            int s=b[g.sites[0]];all[s]++;
            bool ok=true;
            for(int i=0;i<g.n;i++){
                int w=g.sites[i];assert(b[w]==s);if(touched[w])ok=false;
            }
            if(ok){
                for(int i=0;i<g.n;i++)touched[g.sites[i]]=true;
                ct[s]++;tot[s]++;
            }
        }
        cout<<ell<<peak<<" isolated A/B slots "<<all[0]<<" "<<all[1]<<" disjoint A/B stars "<<ct[0]<<" "<<ct[1]<<"\n";
    }
    cout<<"mandatory A to B "<<tot[0]<<" B to A "<<tot[1]<<" total "<<tot[0]+tot[1]<<"\n";
}
