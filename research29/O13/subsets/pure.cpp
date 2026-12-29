#include "tiling.hpp"
using namespace work;
U wide(W m){
    U w=0;
    for(;m;m&=m-1)w|=bit(to48[top(m)]);
    return w;
}
vector<W> maximal(int k, bool vertex){
    map<W,W> family;
    vector<W> all;
    Lint count=0;
    auto subs=subgroups(k);
    for(W m:shapes(k)){
        count+=pop(Piece(m).all);
        Tiles a(m);
        if(a.tilings.empty())continue;
        for(W js=a.all;js;js&=js-1){
            int j=top(js);
            W d=R(L(a.blocked,inv24[j]),j);
            W w=R(m,j);
            if(vertex&&!covered(w,sw[0]&~1u))continue;
            if(k==3||k==8){
                for(W b:subs)if(covered(b,d)){
                    w=b;break;
                }
                assert(pop(Piece(w).stab)==k);
                d=H^w;
            }
            family[d]=w;
        }
    }
    Lint total=1; for(int i=1;i<=k;i++)total=total*(25-i)/i;
    assert(count==total);
    for(auto [d,m]:family){
        assert(Tiles(m).blocked==d);
        bool skip=false;
        for(auto [e,v]:family)if(e!=d&&!(d&~e)){skip=true;break;}
        if(!skip)all.push_back(m);
    }
    cerr<<k<<" "<<total<<" "<<family.size()<<" "<<all.size()<<" "<<vertex<<endl;
    return all;
}
int main(int argc,char**argv){
    start(atoi(argv[1]));
    bool nonedge=atoi(argv[2]);
    auto A=maximal(6,nonedge),B=maximal(4,false),C=maximal(3,false);
    maximal(8,false);
    cerr<<"H "<<wide(H)<<endl;
    cout<<"pure 4 "<<A.size()*B.size()*C.size()<<" 1\n";
    for(W a:A)for(W b:B)for(W c:C)
        cout<<wide(a)<<" "<<wide(b)<<" "<<wide(c)<<"\n";
}
