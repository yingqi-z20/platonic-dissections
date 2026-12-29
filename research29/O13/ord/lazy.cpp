#include "../certificate/consistency.hpp"
#include <ctime>
struct Info {
  Seq labels;
  U possible,probed=0;
  U allowed[64]{};
  signed char stage[64]{};
  bool near;
};
struct Explorer {
  const Problem &b;
  const Patterns &p;
  int cap,cut;
  map<F,Info> data;
  vector<U> incident[64];
  int species[64];
  Info *get(const F&q){
    auto i=data.find(q);
    if(i!=data.end())return &i->second;
    if(int(data.size())>=cap||depth(q)*100>b.range*cut)return nullptr;
    Info &u=data[q];
    auto m=zero(q)?b.apex:b.pool(q);
    u.labels=m;
    U may=0;
    for(int j=0;j<3;j++) for(U t=m[j];t;t&=t-1){
       int h=top(t),s=p.c[j][h];
       may|=bit(s);
       u.allowed[s]|=bit(h);
    }
    u.possible=0;
    for(U s:p.states)if(!(s&~may))u.possible|=s;
    return &u;
  }
  Explorer(const Problem &b,const Patterns &p,int cap,int cut):b(b),p(p),cap(cap),cut(cut){
     for(auto S:p.states)for(U x=S;x;x&=x-1)incident[top(x)].push_back(S);
     for(int i=0;i<3;i++)for(int h=0;h<48;h++)species[p.c[i][h]]=i;
  }
  bool fill(const F&q,Info &u,int s,int n){
     if(!(u.possible&bit(s)))return false;
     if(n==0)return true;
     if(u.stage[s]>=n)return true;
     u.stage[s]=n;
     U done=bit(s);
     while(true){
       U best=0;int mn=100000;
       for(U st:incident[s])if(!(st&~u.possible)){
           U r=st&~done;
           if(!r)return true;
           int penalty=0;
           for(U t=r;t;t&=t-1)penalty+=8-pop(u.allowed[top(t)]);
           if(penalty<mn)mn=penalty,best=r;
       }
       if(!best){u.possible&=~bit(s);return false;}
       while(best){
         int t=top(best),w=100;
         for(U x=best;x;x&=x-1){
           int k=top(x),a=pop(u.allowed[k]);
           if(a<w)w=a,t=k;
         }
         if(!slot(q,u,t,n)){
             u.possible&=~bit(t);break;
         }
         best^=bit(t);done|=bit(t);
       }
     }
  }
  bool compatible(const F&q,int j,int h,int n){
     if(n==0)return true;
     for(int i=0;i<3;i++)if(i!=j){
        F v=add(q,b.d[j][i][h]);
        Info*a=get(v);if(!a)continue;
        if(!(a->labels[i]&bit(h))||!fill(v,*a,p.c[i][h],n-1))return false;
     }
     return true;
  }
  bool slot(const F&q,Info&u,int s,int n){
     if(!(u.possible&bit(s)))return false;
     int j=species[s];
     for(U x=u.allowed[s];x;x&=x-1){
        int h=top(x);
        if(compatible(q,j,h,n))return true;
        u.allowed[s]&=~bit(h);
     }
     return false;
  }
  bool test(int n){
     F q{};
     Info &u=*get(q);
     if(!u.possible)return false;
     for(int level=1;level<=n;level++){
        if(b.ac){
           int f=b.ac==4?0:2;
           if(pop(b.apex[f])!=8)return false;
           for(U x=b.apex[f];x;x&=x-1){
              int h=top(x);
              if(!compatible(q,f,h,level))return false;
           }
        }
        for(U x=u.possible;x;x&=x-1){
           int s=top(x);
           if(!slot(q,u,s,level))u.possible&=~bit(s);
        }
        U rem=0;
        for(U s:p.states)if(!(s&~u.possible))rem|=s;
        u.possible=rem;
        if(!rem)return false;
        if(int(data.size())>=cap)break;
     }
     return true;
  }
};
int main(int argc,char**argv){
 init();string name;int ac,n,m;
 int d=atoi(argv[1]),cut=atoi(argv[2]),cap=atoi(argv[3]);
 int left=0,total=0;long long num=0;
 while(cin>>name>>ac>>n>>m){
   Filter W;
   for(int j=0;j<n;j++){Seq s;for(U&x:s)cin>>x;W.emplace_back(s);}
   while(m--){
      int k;cin>>k;assert(k<=dim);T t{};
      for(int j=0;j<k;j++)for(auto&f:t)for(int&x:f[j])cin>>x;
      Problem b(t,ac);
      vector<Seq> Q;
      int limited=0;
      for(auto&w:W){
         Patterns p(w);
         Explorer e(b,p,cap,cut);
         if(e.test(d)){
             Q.push_back(w.S);
             if(e.data.size()>=cap)limited++;
         }
         num+=e.data.size();
      }
      total+=W.size();left+=Q.size();
      cerr<<name<<" "<<W.size()<<" "<<Q.size()<<" "<<limited<<" "<<left<<"/"<<total<<" "<<num<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
      if(Q.empty())continue;
      cout<<name<<" "<<ac<<" "<<Q.size()<<" 1\n";
      for(auto&w:Q)cout<<w[0]<<" "<<w[1]<<" "<<w[2]<<"\n";
      cout<<k;for(int i=0;i<k;i++)for(auto&f:t)for(int x:f[i])cout<<" "<<x;cout<<"\n"<<flush;
   }
 }
}
