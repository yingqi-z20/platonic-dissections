// Run the previous interval verifier with one disjoint subset of configurations.
// Compile with -I tetra7, C++17. Input arguments: group, job index, job count.
#define main previous_entry
#include "finite_four.cpp"
#undef main
#include <chrono>

int main(int argc, char** argv) {
    ensure(argc==4);
    int n=atoi(argv[1]), piece=atoi(argv[2]), pieces=atoi(argv[3]);
    ensure((n==24||n==60)&&piece>=0&&piece<pieces);
    init_lp();A4::verify();G.init(n,2);
    First::Selection all;all.make(G);
    ensure(all.v.size()==(n==24?5918:57078));
    const auto start=std::chrono::steady_clock::now();
    for(int i=piece;i<(int)all.v.size();i+=pieces){
        auto cfg=all.v[i];
        report.configurations++;
        if (report.configurations%50==1) {
            cerr<<"start "<<i<<" after "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"s ";
            report.show(cerr);
        }
        if(repeatedHalfTurn(cfg)){report.pairs++;continue;}
        if(localAxis(cfg)){report.axial++;continue;}
        if(A4::excluded(A4::identify(G,cfg))){report.small++;continue;}
        firstSetup(cfg);
        for(option=0;option<int(tangent_options.size());option++){
            report.branches++;
            if((n==60&&!cover(cfg,{-1,2}))||!cover(cfg,{0,n==24?1:3}))report.open++;
        }
    }
    cout<<"shard "<<piece<<" of "<<pieces<<" ";
    report.show(cout);
    return report.open?1:0;
}

