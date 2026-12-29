#define TETRA
#include "../flex.cpp"
struct Find:Flex{
    void describe(){
        for(auto &s:hard)s.init(mate.size());cap=mate.size();
        recheck(true);
        for(int k=0;k<2;k++){
            int one=0,small=0,large=0;
            for(int p:holes[k].a){
                int n=reach(p,false);auto*x=V[p/11].x;
                if(n==1)one++;
                if(n<=32)small++;else large++;
                int mx=0,mi=100000;
                for(int i=0;i<n;i++){
                    auto*y=V[q[i]/11].x;mx=max({mx,y[0],y[1]});mi=min(mi,max(y[0],y[1]));
                }
                if(count(k)<24)cout<<k<<" ("<<x[0]<<","<<x[1]<<","<<x[2]<<")/"<<p%11<<" reach "<<n<<" range "<<mi<<".."<<mx<<"\n";
            }
            cout<<"side "<<k<<" total "<<count(k)<<" isolated "<<one<<" small "<<small<<" large "<<large<<"\n";
        }
    }
};
int main(int argc,char**argv){
    assert(argc>=3);for(int i=2;i<argc;i++){
        Find f;cerr<<argv[i]<<" ";cout<<argv[i]<<"\n";f.read(argv[1],argv[i]);f.repair();f.describe();
    }
}
