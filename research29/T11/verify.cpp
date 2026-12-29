// Independent finite verification of T11 placement labels.
// Compile with c++ -std=c++17 -O3 verify.cpp -o verify
// A layer code is supplied on standard input. Only whitespace is ignored.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using Perm = std::array<int,4>;
using namespace std;
void require(bool ok,const char* msg){if(!ok)throw runtime_error(msg);}
int compose(const vector<Perm>& all,const Perm& p,const Perm& g){
    Perm pg;
    for(int i=0;i<4;i++)pg[i]=p[g[i]];
    auto it=find(all.begin(),all.end(),pg);
    require(it!=all.end(),"invalid permutation product");
    return int(it-all.begin());
}
long long choose3(int x){return 1LL*x*(x-1)*(x-2)/6;}
struct Checker {
    int n;long long size;
    vector<uint32_t> occupied;
    vector<Perm> group;
    long long drawn=0,arcs=0,nB=0,gaps=0;
    uint32_t A[24]{},B[24]{};
    int jump[24][4]{};
    static constexpr uint32_t FULL=(1u<<24)-1, TYPE_A=1u<<24, TYPE_B=1u<<25;
    explicit Checker(int N):n(N),size(choose3(n+3)),occupied(size,0){
        Perm id={0,1,2,3};
        do{group.push_back(id);}while(next_permutation(id.begin(),id.end()));
        const int v[4]={-7,2,2,3};
        for(int j=0;j<24;j++){
            const auto &g=group[j];
            int ca=0,cb=0;
            for(auto p:group){
                auto pair=[](int a,int b){return (a==0&&b==2)||(a==2&&b==0)||(a==1&&b==3)||(a==3&&b==1);};
                if(pair(p[0],p[2])){
                    A[j]|=1u<<compose(group,p,g);ca++;
                }
                if(p==Perm{0,1,2,3} || p==Perm{2,1,3,0} || p==Perm{3,1,0,2}){
                    B[j]|=1u<<compose(group,p,g);cb++;
                }
            }
            require(ca==8&&cb==3,"wrong number of placements");
            for(int i=0;i<4;i++)jump[j][i]=v[g[i]];
        }
    }
    // Lexicographic index, summing the sizes of the remaining suffixes.
    long long index(int x,int y,int z)const{
        long long r=n-x+2,s=r-y;
        return size-choose3(n-x+3)+(r*(r-1)-s*(s-1))/2+z;
    }
    int token(){
        int ch;
        do{ch=cin.get();}while(ch==' '||ch=='\t'||ch=='\r'||ch=='\n');
        return ch;
    }
    void run(bool partial){
        for(int x=0;x<=n;x++)for(int y=0;y<=n-x;y++)for(int z=0;z<=n-x-y;z++,drawn++){
            int h=n-x-y-z;
            require(index(x,y,z)==drawn,"index mismatch");
            int ch=token();
            auto &m=occupied[drawn];
            if(ch=='.'){
                m|=TYPE_B;nB++;continue;
            }
            require(!m,"incoming arc at A site");
            m=TYPE_A;
            for(int i=0;i<3;i++){
                if(i)ch=token();
                if(partial&&ch=='?'){gaps++;continue;}
                require(ch>='A'&&ch<='X',"expected placement label");
                int j=ch-'A';auto &d=jump[j];
                int a=x+d[0],b=y+d[1],c=z+d[2],e=h+d[3];
                require(a>=0&&b>=0&&c>=0&&e>=0&&a+b+c+e==n,"translated point outside layer");
                auto &other=occupied[index(a,b,c)];
                require(!(other&TYPE_A),"arc enters an A site");
                require(!(m&A[j])&&!(other&B[j]),"duplicate placement coverage");
                m|=A[j];other|=B[j];arcs++;
            }
            require(partial||m==(TYPE_A|FULL),"incomplete A site");
        }
        require(token()==char_traits<char>::eof(),"trailing data");
        require(drawn==size,"wrong number of sites");
        for(auto m:occupied){
            require((m&TYPE_A)||(m&TYPE_B),"unclassified site");
            require(partial||(m&FULL)==FULL,"missing images");
        }
        require(partial||(11*arcs==24*size&&11*nB==3*size),"wrong totals");
        cout<<"N="<<n<<" sites="<<size<<" A="<<size-nB<<" B="<<nB<<" prototype_cells="<<arcs;
        if(partial)cout<<" gaps="<<gaps<<"+"<<8*nB-arcs<<" PARTIAL\n";
        else cout<<" images="<<arcs*11<<" COMPLETE\n";
    }
};
int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    try{
        require(argc==2||(argc==3&&string(argv[2])=="--partial"),"usage: verify N [--partial] < code");
        int n=stoi(argv[1]);require(n>0&&n<=1200,"layer out of verifier range");
        Checker ck(n);
        try{ck.run(argc==3);}
        catch(...){cerr<<"site "<<ck.drawn<<" ";throw;}
        return 0;
    }catch(const exception &e){cerr<<e.what()<<"\n";return 1;}
}
