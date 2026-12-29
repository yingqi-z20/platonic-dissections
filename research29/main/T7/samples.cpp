// Check both full angular ranges of each listed choice, ignoring any recorded
// narrow interval. Useful for retesting branches that did not close previously.
#define main previous_entry
#include "finite_four.cpp"
#undef main
#include <sstream>
int main(){
    init_lp(); A4::verify();
    std::string line,s;
    int n,op,prev=-1;
    Four c;
    unsigned int failures=0, count=0;
    while(getline(cin,line)){
        std::istringstream ss(line);
        if(!(ss>>s>>n>>c.r>>c.q1>>c.q2>>c.q3>>c.def>>s>>op))continue;
        ensure(s=="option" && (n==24 || n==60));
        if(n!=prev){G.init(n,2);prev=n;tab.clear();}
        report={}; times_={};
        firstSetup(c);
        ensure(op>=0 && op<(int)tangent_options.size());
        option=op;
        ++count;
        if((n==60 && !cover(c,{-1,2})) || !cover(c,{0,n==24?1:3})) {
            ++failures; report.open++;
        }
        cout<<"choice "<<count<<" ";
        report.show(cout);
    }
    ensure(count>0);
    return failures?1:0;
}
