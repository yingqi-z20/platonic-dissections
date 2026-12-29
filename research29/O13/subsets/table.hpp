#pragma once
#include "../certificate/probe.hpp"
#include <chrono>
#include <numeric>
#include <unordered_set>
#include <random>
#include <fstream>
using namespace std;
namespace work {
using W=uint32_t;
using Lint=uint64_t;
constexpr W H=(1u<<24)-1;
constexpr W mark(int j){return 1u<<j;}
constexpr int xi(int e){return 2*(abs(e)-1)+(e<0);}
int to48[24],to24[48],inv24[24],M[24][24],axis[24][6];
W sw[6],rMask[24][3][256],lMask[24][3][256];
inline W transform(W m,W T[3][256]){
    return T[0][m&255]|T[1][(m>>8)&255]|T[2][m>>16];
}
inline W R(W m,int g){return transform(m,rMask[g]);}
inline W L(W m,int g){return transform(m,lMask[g]);}
W normalize(W m){
    W low=H;
    for(W a=m;a;a&=a-1)low=min(low,R(m,inv24[top(a)]));
    return low;
}
W representative(W m){
    W low=H;
    for(int i=0;i<24;i++)low=min(low,R(m,i));
    return low;
}
void start(int mode){
    init();
    int n=0;
    fill(to24,to24+48,-1);
    for(int j=0;j<48;j++){
        auto a=G[j];
        bool cyc=(abs(a[0])%3+1)==abs(a[1]);
        bool plus=a[0]*a[1]*a[2]>0;
        if((mode==0&&cyc==plus)||(mode==1&&plus)||(mode==2&&cyc)){
            to48[n]=j;to24[j]=n++;
        }
    }
    assert(n==24&&to48[0]==0);
    for(int h=0;h<24;h++){
        inv24[h]=to24[inv[to48[h]]];
        for(int g=0;g<24;g++){
            M[h][g]=to24[pr[to48[h]][to48[g]]];
            assert(M[h][g]>=0);
        }
        for(int j=0;j<6;j++)axis[h][j]=xi(act(to48[h],(j%2?-1:1)*(j/2+1)));
        sw[axis[h][0]]|=mark(h);
    }
    for(int i=0;i<6;i++)assert(pop(sw[i])==4);
    for(int i=0;i<24;i++)for(int j=0;j<3;j++)for(int b=1;b<256;b++){
        int h=j*8+top(b);
        rMask[i][j][b]=rMask[i][j][b&(b-1)]|mark(M[h][i]);
        lMask[i][j][b]=lMask[i][j][b&(b-1)]|mark(M[i][h]);
    }
}
vector<W> shapes(int n){
    vector<W> v;
    for(W m=mark(n)-1;m<=H;){
        if((m&1)&&normalize(m)==m)v.push_back(m);
        W x=m&-m,y=m+x;
        m=y+(((m^y)/x)>>2);
    }
    return v;
}
struct Piece{
    W base,mask[24],by[24]={},slot[24],all=0,stab=0;
    int n;
    bool trans=false;
    Piece(W m):base(m),n(pop(m)){
        for(int g=0;g<24;g++){
            mask[g]=R(m,g);
            for(int j=0;j<=g;j++)if(mask[j]==mask[g]){
                if(j==g)all|=mark(g);
                slot[g]=j;
                break;
            }
            if(mask[g]==m)stab|=mark(g);
            for(W v=mask[g];v;v&=v-1)by[top(v)]|=mark(g);
        }
        if(n==6)for(int s=0;s<6;s++){
            W a=0;
            for(W x=m;x;x&=x-1)a|=mark(axis[top(x)][s]);
            if(pop(a)==6)trans=true;
        }
    }
    bool tile(W remain)const{
        if(!remain)return true;
        for(W v=by[top(remain)]&all;v;v&=v-1){
            W w=mask[top(v)];
            if(!(w&~remain)&&tile(w^remain))return true;
        }
        return false;
    }
    int stability()const{
        int r=0;
        for(int j=0;j<24;j++)if(normalize(L(base,j))==base)r++;
        return r;
    }
};
}
