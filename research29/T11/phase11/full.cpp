#define TETRA
#include "../flex.cpp"
int main(int argc,char**argv){
    assert(argc>=5);
    Flex g;g.read(argv[1],argv[2]);g.prefix=argv[3];
    g.repair();
    cerr<<"whole graph repaired "<<g.count(0)<<" "<<g.count(1)<<endl;
    rnd.x=argc>5?stoll(argv[5]):271;
    g.search(stod(argv[4]),argc>6?stod(argv[6]):.21,argc>7?stod(argv[7]):2.05,argc>8?stoi(argv[8]):30,2);
}
