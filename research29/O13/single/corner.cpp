#include "clip.hpp"
#include "extended.hpp"
#include <fstream>
using D=array<int,4>;
D front(V a){
 D z;
 for(int q=0;q<4;q++)z[q]=a[0]+((q&1)?1:-1)*a[1]+((q&2)?1:-1)*a[2];
 return z;
}
V recover(D d){
 assert(d[0]+d[3]==d[1]+d[2]);
 return {-d[0]-d[3],d[0]-d[1],d[0]-d[2]};
}
V sum(V x,V y,int s=1){
 for(int i=0;i<3;i++)x[i]+=s*y[i];return x;
}
struct Device{
 const Grammar&t;
 const Problem&p;
 const Cap &c;
 const Signs&s;
 Device(const Grammar&t,const Problem&p,const Cap&c,const Signs&s):t(t),p(p),c(c),s(s){}
 bool forced(V q){
    D f=front(q); if(*max_element(f.begin(),f.end())>0||-100*(*min_element(f.begin(),f.end()))>c.high[0])return false;
    U may=0;
    for(int i=0;i<3;i++)for(int h=0;h<48;h++)if(i||h){
       bool ok=true;
       for(int a=0;a<4;a++)if(f[a]+s.shell[i][h][a][0]>0)ok=false;
       if(ok)may|=t.bitno[48*i+h];
    }
    for(U m:t.states)if(!(m&~may))return false;
    return true;
 }
 int check(){
    int result=0;
    for(int i=0;i<3;i++)for(int j=i;j<3;j++)for(int h=0;h<48;h++){
       if(G[h][0]!=1||(!h&&i==j))continue;
       U a=t.bitno[48*i],b=t.bitno[48*j+h];bool co=false;
       if(a!=b)for(U m:t.states)if((m&a)&&(m&b)){co=true;break;}
       if(co)continue;
       V d=sum(p.t[i][0],act(inv[h],p.t[j][0]),-1);
       if(norm(d)<c.r[0])return 3;
       D x=front(d);for(int&v:x)v=max(v,0);
       int m=x[0]+x[3]-x[1]-x[2];
       int w=m<0?0:1;
       for(int u=0;u<=8;u++){
         D y=x;
         y[w]+=abs(m)*u/8;
         y[3-w]+=abs(m)*(8-u)/8;
         V q=recover(y);for(int &x:q)x/=2;
         V r=act(h,sum(q,d));
         if(forced(q)&&forced(r))result=max(result,(u==0||u==8)?2:1);
       }
    }
    return result;
 }
};
int main(int argc,char**argv){
 init();
 string name;int n,m,ac;ifstream f(argv[1]);f>>name>>ac>>n>>m;
 vector<Grammar>S;
 for(int j=0;j<n;j++){Seq a;for(U&x:a)f>>x;S.emplace_back(a);}
 int i,k;int counts[4]={};
 while(cin>>i>>k){
   T t{};assert(k<=dim);
   for(int j=0;j<k;j++)for(auto&v:t)for(int&x:v[j]){cin>>x;x*=16;}
   int num;cin>>num;
   Problem p(t,4); Signs q(p,k);
   for(int j=0;j<num;j++){
      int g;cin>>g; Cap c(q,S.at(g));Device test(S[g],p,c,q);
      int r=test.check();counts[r]++;
      cout<<i<<" "<<g<<" "<<r<<" "<<c.r[0]<<" "<<c.major[0]<<endl;
   }
 }
 for(int v:counts)cerr<<v<<" ";cerr<<endl;
}
