#include "shapes.hpp"
using namespace nine;
int main(int argc,char**argv){
    int mode=atoi(argv[1]);
    setup(mode);
    Match db;
    Test test(mode);
    auto v=makePlans();
    for(auto&s:v)s.make(db,argv[2]);
    int pairs=0;
    auto F=fixSum();
    int along=0;
    for(int h:F)if(to24[h]>0)along=to24[h];
    assert(along>0);
    for(W A=mark(9)-1;A<=H;){
       Flag cap=db.covers(A);
       if(cap){
          pairs++;
          W slot[24];
          for(int i=0;i<24;i++)slot[i]=R(A,i);
          bool low=true;
          vector<int>stab;
          for(int h:F){
             W m=twist(A,h);
             if(m<A)low=false;
             if(m==A)stab.push_back(h);
          }
          for(auto&x:v)x.add(A,cap,slot,along,test,low,stab);
       }
       W j=A&-A,k=A+j;
       A=k+(((A^k)/j)>>2);
    }
    cerr<<mode<<" admissible A "<<pairs<<" cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
    for(auto&x:v){
       assert(!x.out.is_open()||x.out.good());
       cerr<<x.key<<" "<<x.holes.size()<<" "<<x.all<<" "<<x.viable<<" "<<x.kept<<endl;
    }
}
