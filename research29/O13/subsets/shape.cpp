#include "table.hpp"
using namespace work;
int main(int argc,char **argv){
    start(atoi(argv[1]));
    for(int n=1;n<=11;n++){
        int orb=0,tiled=0,tr=0,coset=0;
        auto X=shapes(n);
        for(W m:X){
            Piece u(m);
            int r=u.stability();
            orb+=r;
            coset+=pop(u.stab)==n;
            if(24%n==0&&u.tile(H)){
                tiled++;
                tr+=u.trans;
            }
        }
        cout<<n<<" "<<X.size()<<" "<<orb/24<<" "<<tiled<<" "<<tr<<" "<<coset<<endl;
    }
}
