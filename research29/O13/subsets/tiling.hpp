#pragma once
#include "table.hpp"
namespace work {
using namespace std;
struct Tiles:Piece{
    vector<W> tilings;
    W blocked=0,required=H;
    int rank=0;
    bool replaceable=false;
    vector<V> space;
    static V cross(V a,V b){
        return {a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};
    }
    void join(V x){
        if(rank==3||x==V{})return;
        if(rank==1&&cross(space[0],x)==V{})return;
        if(rank==2&&!dot(cross(space[0],space[1]),x))return;
        space.push_back(x);rank++;
    }
    Tiles(W m):Piece(m){
        gen(H^m,1);
        for(W x:tilings){
            required&=x;
            blocked|=x;
            int a[3][3]{};
            for(W v=x;v;v&=v-1){
                auto g=G[to48[top(v)]];
                for(int i=0;i<3;i++)a[abs(g[i])-1][i]+=g[i]>0?1:-1;
            }
            for(int i=0;i<3;i++)join({a[0][i],a[1][i],a[2][i]});
        }
        blocked&=~W(1);
    }
    void gen(W r,W x){
        if(!r){
            tilings.push_back(x);
            return;
        }
        for(W y=by[top(r)];y;y&=y-1){
            W w=mask[top(y)];
            if(!(w&~r))gen(r^w,x|mark(top(y)));
        }
    }
};
vector<W> subgroups(int k){
    vector<W> v;
    for(W m:shapes(k))if(pop(Piece(m).stab)==k)v.push_back(m);
    return v;
}
bool covered(W m, W x){
    // m^{-1}m avoids the nontrivial elements of XX^{-1}
    for(W a=m;a;a&=a-1)if(L(m,inv24[top(a)])&x)return false;
    return true;
}
}
