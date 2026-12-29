#include "roots.hpp"
#include <fstream>
int main(int argc,char**argv){
  init();
  string name;int n,m,ac;
  ifstream f(argv[1]);
  f>>name>>ac>>n>>m;assert(f&&ac==4);
  vector<Grammar> S;
  for(int j=0;j<n;j++){Seq a;for(U&x:a)f>>x;S.emplace_back(a);}
  int d=atoi(argv[2]),cut=atoi(argv[3]),limit=atoi(argv[4]);
  int lo=argc>5?atoi(argv[5]):0,hi=argc>6?atoi(argv[6]):100000000;
  int i,k;int steps=atoi(argv[7]),budget=atoi(argv[8]);
  long long left=0,processed=0;
  while(cin>>i>>k){
    T t{};assert(k<=dim);
    for(int j=0;j<k;j++)for(auto&v:t)for(int&x:v[j])cin>>x;
    extra={};for(int j=0;j<k;j++)for(int&v:extra[j])cin>>v;
    vector<int> input;
    if(argc>7){
       int count;cin>>count;
       input.resize(count);for(int&x:input)cin>>x;
    }else{
       input.resize(n);iota(input.begin(),input.end(),0);
    }
    assert(cin);
    if(i<lo||i>=hi)continue;
    Problem p(t,4);
    Bucket b(p,d,cut,limit,k);
    vector<int>out;
    for(int g:input)if(b.test(S[g],steps,budget))out.push_back(g);
    left+=out.size();processed+=input.size();
    cerr<<i<<" "<<k<<" "<<b.node.size()<<" "<<b.forms.size()<<" "<<out.size()<<" "<<left<<"/"<<processed<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    if(!out.empty()){
       cout<<i<<" "<<k;for(int j=0;j<k;j++)for(auto&v:t)for(int x:v[j])cout<<" "<<x;
       cout<<" "<<out.size();for(int x:out)cout<<" "<<x;cout<<"\n";
    }
  }
}
