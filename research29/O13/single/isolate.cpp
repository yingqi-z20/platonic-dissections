#include "isolate.hpp"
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
    vector<Cap> caps;map<pair<Sgn,int>,vector<int>> groups;
    for(int a=0;a<int(input.size());a++){
       caps.emplace_back(s,S.at(input[a]),pole(S.at(input[a])));
       auto& c=caps.back();
       if(compat(Cone(k),c.distinct))groups[{c.high,c.axis}].push_back(a);
    }
    vector<int>out;
    size_t nn=0,ff=0;
    assert(input.size()==1);
    int work=0,leaves=0;
    set<array<long long,dim>> rays;
    for(auto &[base,ids]:groups){
       Bucket b(p,d,cut,limit,k,base.first,ids,caps,S,input);nn+=b.node.size();ff+=b.forms.size();
       for(int a:ids)if(b.test(S[input[a]],steps,budget,a))out.push_back(input[a]);
       work=b.work;leaves=b.leaves;rays.swap(b.rays);
       assert(bool(leaves)==!out.empty());
    }
    cout<<i<<" "<<k<<" "<<input[0]<<" "<<work<<" "<<leaves<<" "<<rays.size();
    for(auto &v:rays)for(int j=0;j<k;j++)cout<<" "<<v[j];
    cout<<endl;
    sort(out.begin(),out.end());
    left+=out.size();processed+=input.size();
    cerr<<i<<" "<<k<<" "<<nn<<" "<<ff<<" "<<out.size()<<" "<<left<<"/"<<processed<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
  }
}
