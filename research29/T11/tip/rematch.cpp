#define CUBE_LIBRARY
#include "../cube.cpp"
struct NewTip:Cube{
#include "rematch.hpp"
};
int main(int argc,char**argv){
    assert(argc==11);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    NewTip t;t.build(stoi(argv[1]),argv[2]);
    rnd.x=stoull(argv[5]);
    t.solve([&](const string&path){t.output(path);},argv[3],stoi(argv[4]),
        stod(argv[6]),stod(argv[7]),stod(argv[8]),stoi(argv[9]),stoi(argv[10]));
}
