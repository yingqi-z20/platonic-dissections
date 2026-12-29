#define NO_ATOM_MAIN
#include "atoms.cpp"
int main(int argc,char**argv){
    init();int budget=argc>1?atoi(argv[1]):100;
    auto trial=shapes({4,4,3});
    long cnt[8][5]{};
    Grid grid;Abstract solve;
    for(int j=0;j<2;j++)for(int a=0;a<4;a++){
        vector<Shape> allowed;
        Off prototype={X{1,1,0,0},X{1,1,0,0},X{1,1,0,0}};
        prototype[j]={};prototype[j][a]=2;
        for(auto A:trial)if(reaches(prototype,A,2)&&rankcheck(Off{},A))allowed.push_back(A);
        cerr<<"group "<<j<<" peak "<<a<<" orientations "<<allowed.size()<<"\n";
        if(allowed.empty())continue;
        for(int x=1;x<16;x++)for(int y=1;y<16;y++){
            if((x&y)>>a&1)continue;
            vector<int> b,c;
            for(int t=0;t<4;t++){if(x>>t&1)b.push_back(t);if(y>>t&1)c.push_back(t);}
            if(b.size()<2||c.size()<2)continue;
            Atoms T;
            auto walk=[&](auto&&self,int r,int s)->void{
                array<int,3> u{};u[j]=a;u[(j+1)%3]=b[r];u[(j+2)%3]=c[s];T.push_back(u);
                bool br=(r+1<(int)b.size()),cs=(s+1<(int)c.size());
                if(br)self(self,r+1,s);
                if(cs)self(self,r,s+1);
                if(br&&cs)self(self,r+1,s+1);
                if(!br&&!cs){
                    int k=T.size();
                    if(x!=y||b.size()!=(size_t)k){
                        grid.build(T,0);
                        for(auto A:allowed){
                            cnt[k][0]++;
                            int v=solve.test(grid,A,budget);
                            if(!v)continue;
                            cnt[k][1]++;if(v==1)cnt[k][2]++;
                            for(auto n:A)cout<<n<<" ";
                            cout<<k;for(auto f:T)cout<<" "<<f[0]*16+f[1]*4+f[2];cout<<"\n";
                        }
                    }
                }
                T.pop_back();
            };
            walk(walk,0,0);
        }
        cerr<<"t "<<double(clock())/CLOCKS_PER_SEC<<"\n";
        for(int k=2;k<7;k++)cerr<<"atoms "<<k<<" tested "<<cnt[k][0]<<" after sparse "<<cnt[k][1]<<" feasible "<<cnt[k][2]<<"\n";
    }
}
