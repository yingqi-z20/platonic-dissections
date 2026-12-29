#include <algorithm>
#include <array>
#include <vector>
#include <cassert>
#include <iostream>
#include <fstream>
#include <string>
using namespace std;
int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    if(argc!=9){cerr<<"replace N radius in out v0 v1 v2 v3 (use - to skip)\n";return 2;}
    int n=stoi(argv[1]),r=stoi(argv[2]);
    ifstream orig(argv[3]);ofstream f(argv[4]);
    ifstream patches[4];bool use[4];
    for(int i=0;i<4;i++)if((use[i]=string(argv[5+i])!="-"))patches[i].open(argv[5+i]);
    vector<array<char,3>> patch[4];
    auto M=[](int r){return (r+1)*(r+2)*(r+3)/6;};
    for(int j=0;j<4;j++)if(use[j]){
        patch[j].resize(M(r));auto &in=patches[j];
        for(auto &a:patch[j]){in>>a[0];if(a[0]!='.')in>>a[1]>>a[2];assert(in);}
    }
    int t=0;
    assert(2*r<n);
    for(int x=0;x<=n;x++)for(int y=0;y<=n-x;y++)for(int z=0;z<=n-x-y;z++,t++){
        int vs[4]={x,y,z,n-x-y-z};
        char a[3];orig>>a[0];if(a[0]!='.')orig>>a[1]>>a[2];assert(orig);
        for(int j=0;j<4;j++)if(vs[j]>=n-r&&use[j]){
            int w[3];for(int k=0,h=0;k<4;k++)if(k!=j)w[h++]=vs[k];
            int u=M(r)-M(r-w[0])+w[1]*(2*(r-w[0])+3-w[1])/2+w[2];
            auto &s=patch[j][u];copy(s.begin(),s.end(),a);
        }
        f<<a[0];if(a[0]!='.')f<<a[1]<<a[2];if(t%100==99)f<<'\n';
    }
    for(int j=0;j<4;j++)if(use[j]){char c;patches[j]>>c;assert(!patches[j]);}
}
