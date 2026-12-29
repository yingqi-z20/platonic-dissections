// C++17 accelerator for the exact, integer-only replay of I50 cap covers.
// Input is the labeling supplied by phases.py and check_caps.py.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using P = std::array<int,4>;   // i,l,j,k
using Step = std::array<int,3>;
using Tile = std::array<Step,5>;
struct Site { P point, threshold; int key; };
constexpr int K=9;
int length, index_now;
void require(bool x,const char* what){
    if(!x)throw std::runtime_error("L="+std::to_string(length)+" phase="+std::to_string(index_now)+" "+what);
}
int addr(int i,int l,int j,int k){
    require(i>=0&&i<35&&l>=0&&l<length&&j>=0&&j<=60&&k>=-120&&k<=42,"outside coordinate box");
    return (((i*5+l)*61+j)*163+k+120);
}
int positive(int x){return std::max(x,0);}
int main(int argc,char**argv){
    try{
        require(argc==2,"need one file containing the uncompressed records");
        std::ifstream bin(argv[1],std::ios::binary);
        std::ios::sync_with_stdio(false);
        std::array<Tile,84> tiles;
        for(auto &u:tiles)for(auto &v:u)for(auto &x:v)std::cin>>x;
        int batches;std::cin>>batches;
        long long total=0,signals=0;
        std::vector<int> alive(35*5*61*163,-1);
        int epoch=0;
        for(int pass=0;pass<batches;pass++){
            int n,cnt;
            std::cin>>length>>n>>cnt;
            require(length==3||length==5,"bad length");
            std::array<int,5> roof;
            for(int i=0;i<length;i++)std::cin>>roof[i];
            std::vector<Site> data(n);
            for(auto &s:data){
                for(int &x:s.point)std::cin>>x;
                for(int &x:s.threshold)std::cin>>x;
                auto [i,l,j,k]=s.point;
                s.key=addr(i,l,j,k);
                require(k<=roof[l],"bad top");
            }
            std::vector<int> taken; taken.reserve(n);
            long long t=0,removed=0;
            for(int c=0;c<cnt;c++){
                int nb;
                P threshold;
                std::cin>>index_now>>nb;
                for(auto &x:threshold)std::cin>>x;
                require(std::cin&&nb>=length&&nb<=length+n/5,"bad record");
                std::vector<unsigned char> code(nb);
                bin.read(reinterpret_cast<char*>(code.data()),nb);
                require(bool(bin),"unexpected end");
                ++epoch;taken.clear();
                int maxj[5]={-1,-1,-1,-1,-1},minij[5]={200,200,200,200,200};
                for(int u=0;u<n;u++){
                    const auto &s=data[u];
                    const P &r=s.threshold;
                    if((r[0]>threshold[0])|(r[1]>threshold[1])|(r[2]>threshold[2])|(r[3]>threshold[3]))continue;
                    alive[s.key]=epoch;
                    taken.push_back(u);
                    auto [i,l,j,k]=s.point;
                    if(k==roof[l]){
                        require(i>=K,"non-horizontal top");
                        maxj[l]=std::max(maxj[l],j);minij[l]=std::min(minij[l],i+j);
                    }
                }
                auto mark=[&](int key){
                    require(alive[key]==epoch,"repeated or absent site");
                    alive[key]=-1;
                };
                for(int l=0;l<length;l++){
                    require(maxj[l]>=0&&code[l]<5,"invalid output");
                    int parts[5][2]={{0,0},{3,3},{2,0},{3,0},{2,2}};
                    for(int b=0;b<2;b++){
                        for(int t=0;t<parts[code[l]][b];t++){
                            int y=(b?8:4)+t, z=(b?5:9)-t;
                            int j=maxj[l]-z, i=minij[l]+y-j;
                            require(i>=K,"port below shift");
                            mark(addr(i,l,j,roof[l]));removed++;
                        }
                    }
                }
                int z=length;
                for(int u:taken){
                    const Site &s=data[u];
                    if(alive[s.key]!=epoch)continue;
                    require(z<nb&&code[z]<84,"missing or invalid template");
                    int type=code[z++];
                    auto [i,l,j,k]=s.point;
                    for(auto [di,dj,dk]:tiles[type]){
                        int r=l+positive(i+di-K)-positive(i-K)-(type/42)*di;
                        mark(addr(i+di,r,j+dj,k+dk));
                    }
                    t++;
                }
                require(z==nb,"trailing template");
            }
            total+=t;signals+=removed;
            std::cout<<"I50: length "<<length<<", "<<cnt<<" cases, "<<t<<" packets, "
                     <<removed<<" outgoing sites."<<std::endl;
        }
        require(bin.peek()==std::char_traits<char>::eof(),"trailing bytes");
        std::cout<<"I50 cap totals: "<<total<<" packets, "<<signals<<" outgoing sites, "
                 <<5*total+signals<<" sites."<<std::endl;
    }catch(const std::exception&e){
        std::cerr<<e.what()<<std::endl;return 1;
    }
}
