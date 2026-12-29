// Collapse whole sets of eleven residual slots without destabilizing the nucleus.
#define STRATA_LIBRARY
#include "strata.cpp"
struct Trim:Strata{
    int tries=0;
    int shave(int k,int budget,int free=0){
        vector<int>&w=wanted[k][0];int got=0;
        cap=budget;
        for(int j=w.size()-1;j>=0&&diff()*(2*k-1)>0;j--){
            swap(w[j],w[rnd(j+1)]);int u=w[j];
            int prior=count(k^1);int hard0=h(k^1);
            tries++;change(u);int loss=count(k^1)-prior;
            if(!loss||(loss<=free&&h(k^1)<=hard0)){
                commit();got++;
            }else{undo();V[u].type^=1;}
        }
        return got;
    }
    void runtrim(string path,int secs,int limit,int frees){
        double start=sec(),best=1e30;
        for(int i=0;;i++){
            cap=38;scan();
            int e=count(0)*8+count(1)*3;
            if(e<best){best=e;output(path+".best");status(path,1500);}
            cerr<<"round "<<i<<" t "<<sec()-start<<" deficits "<<count(0)<<" "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" e "<<e<<"\n";
            if(sec()-start>=secs||!diff())break;
            int k=diff()>0;tries=0;
            int got=shave(k,limit);
            if(got<3)got+=shave(k,min(100000,16*limit),frees);
            cerr<<"accepted "<<got<<" / "<<tries<<"\n";
            if(!got)break;
        }
    }
};
int main(int argc,char**argv){
    assert(argc>=6);cin.tie(nullptr);ios::sync_with_stdio(false);
    Trim z;z.build(stoi(argv[1]),argv[2]);
    z.runtrim(argv[3],stoi(argv[4]),stoi(argv[5]),argc>6?stoi(argv[6]):1);
}
