#include "focus.hpp"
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
    vector<int> input;
    if(argc>7){
       int count;cin>>count;
       input.resize(count);for(int&x:input)cin>>x;
    }else{
       input.resize(n);iota(input.begin(),input.end(),0);
    }
    assert(cin);
    if(i<lo||i>=hi)continue;
    T scale=t;for(auto&m:scale)for(auto&v:m)for(int&x:v)x*=2;
    Problem p(scale,4);
    Signs s(p,k);
    vector<Cap> caps;map<Sgn,vector<int>> groups;
    for(int a=0;a<int(input.size());a++){
       caps.emplace_back(s,S.at(input[a]));
       auto& c=caps.back();
       if(compat(Cone(k),c.distinct))groups[c.high].push_back(a);
    }
    vector<int>out;
    size_t nn=0,ff=0;
    for(auto &[base,ids]:groups){
       Bucket b(p,d,cut,limit,k,base,ids,caps,S,input);nn+=b.node.size();ff+=b.forms.size();
       if(argc>=15){b.d_child=atoi(argv[9]);b.c_child=atoi(argv[10]);b.n_child=atoi(argv[11]);b.depth_child=atoi(argv[12]);b.budget_child=atoi(argv[13]);b.allow=atoi(argv[14]);}
       reports=argc>15;
       for(int a:ids){
          b.attempts=0;
          if(b.test(S[input[a]],steps,budget,a))out.push_back(input[a]);
       }
    }
    sort(out.begin(),out.end());
    left+=out.size();processed+=input.size();
    cerr<<i<<" "<<k<<" "<<nn<<" "<<ff<<" "<<out.size()<<" "<<left<<"/"<<processed<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    if(!out.empty()){
       cout<<i<<" "<<k;for(int j=0;j<k;j++)for(auto&v:t)for(int x:v[j])cout<<" "<<x;
       cout<<" "<<out.size();for(int x:out)cout<<" "<<x;cout<<"\n";
    }
  }
}
