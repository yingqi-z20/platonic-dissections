#define DRIVE_LIBRARY
#include "drive.cpp"
#include "auction.hpp"
int main(int argc,char **argv){
    if(argc<4)return 2;
    Auction g;
    g.create(atoi(argv[1]),0,argv[2]);
    g.cap=300;g.recheck(false);
    g.exact(true,argc>4?atoi(argv[4]):-1,argc>5?atoi(argv[5]):Auction::INF);
    g.recheck(false);
    cerr<<"maximum? free "<<g.count(0)<<" "<<g.count(1)<<" hard "<<g.h(0)<<" "<<g.h(1)<<"\n";
    g.save(argv[3]);
}
