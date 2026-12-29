#include "tiling.hpp"
using namespace work;
int main(int argc,char**argv){
    start(atoi(argv[1]));
    for(int k:{3,4,6,8,12}){
        auto L=subgroups(k);
        map<array<int,5>,int> count;
        map<W,int> classes;
        map<W,W> alt;
        int z=0,t=0,f=0;
        for(W m:shapes(k)){
            Tiles a(m);
            if(!a.tilings.size())continue;
            z++;
            for(W b:L)if(covered(b,a.blocked))a.replaceable=true;
            f+=!a.replaceable;t+=!a.replaceable&&a.trans;
            ++count[{a.rank,a.replaceable,pop(a.required),a.trans,pop(a.blocked)}];
            classes[a.blocked]++;
            alt[a.blocked]=m;
        }
        cout<<"k "<<k<<" tiles "<<z<<" notcoset "<<f<<" trans "<<t<<" families "<<classes.size()<<endl;
        int types=0,hard=0;
        for(auto [m,v]:classes){
            bool ok=false;
            for(auto [q,w]:classes)if(q!=m&&!(m&~q))ok=true;
            if(!ok)types++;
            bool adj=false;
            for(W b:L)if(covered(b,m))adj=true;
            if(!ok&&!adj)hard++;
        }
        cout<<"maximal "<<types<<" hard "<<hard<<endl;
        for(auto [a,n]:count)if(!a[1])cout<<"  rank="<<a[0]<<" fixed="<<a[2]<<" tr="<<a[3]<<" diff="<<a[4]<<" count="<<n<<endl;
    }
}
