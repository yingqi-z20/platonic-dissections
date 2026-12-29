// A fixed point check for the two-pair diameter estimate. No floating point
// comparisons decide the result, including for square roots.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cmath>
#include <iostream>
using namespace std;
using Z = int64_t;
using Wide = __int128_t;
constexpr Z N = Z(1) << 30;
struct I {
  Z a, b;
  I(Z t=0): a(t*N), b(t*N) {}
  I(Z l, Z r): a(l), b(r) {assert(a<=b && a>=-512*N && b<=512*N);}
};
I operator+(I x,I y){return {x.a+y.a,x.b+y.b};}
I operator-(I x,I y){return {x.a-y.b,x.b-y.a};}
I operator*(I x,I y){
  Wide p=Wide(x.a)*y.a,q=Wide(x.a)*y.b,u=Wide(x.b)*y.a,v=Wide(x.b)*y.b;
  return {Z((min({p,q,u,v})-(N-1))/N),Z((max({p,q,u,v})+(N-1))/N)};
}
I sq(I x){
  I t=x*x;
  t.a=max(t.a,Z(0));return t;
}
Z floorRoot(Z a){
  if(a<=0)return 0;
  Wide c=Wide(a)*N;
  Z r=sqrt(double(c));
  while(Wide(r)*r>c)--r;
  while(Wide(r+1)*(r+1)<=c)++r;
  return r;
}
I rt(I t){return {floorRoot(t.a),floorRoot(t.b)+1};}
// Upper bound (in N units) for the distance to the nearest cone ray.
Z chord(I num,I den) {
  if(den.a<=0 || 5*num.b>=6*den.a)return N;
  Z s=max(N,Z((Wide(num.b)*N+den.a-1)/den.a));
  I t(s,s),v=4-3*sq(t);
  if(v.a<0)return N;
  return rt(2-I(N/2,N/2)*(3*t+rt(v))).b;
}
uint64_t nodes=0,pass[5]={};
int top=0;
int rule(I p,I h,I q,int swap){
  if(9*p.a>=4*N || h.a>p.b || q.b<h.a)return 1;
  if(128*p.b<=N)return 2;
  I x=2+p-q,y=1-3*p+q,z=p+h;
  if(3*x.b<=5*N || x.b<y.a || y.b<z.a)return 1;
  I K=2*sq(p)+sq(q-2*p)+sq(h)-q;
  I L=1+2*K,t=1+K-h,u=1+K+h;
  if(L.b<0||t.b<=0||u.b<=0||sq(L).b<(u*t).a|| (3+K-q).a>4*N)return 1;
  I g=2+h-q,k=swap?y-z:I(0);
  I R2=sq(g)+sq(k);
  if(R2.a>4*N)return 1;
  R2.b=min(R2.b,4*N);
  I B=R2-g,C=R2-k;
  if(B.b<=0 || sq(B).b<(t*R2).a || C.b<=0 || sq(C).b<(u*R2).a)return 1;
  I F=rt(u*R2);
  Z a=chord(L,rt(t*u)),b=chord(B,rt(t*R2));
  // Two minus twice the cosine, i.e. the squared chord, equals 2-C/F.
  auto incompatible=[&](Z rad){
    if(rad>=N/2 || F.a<=0)return false;
    I e(rad,rad);
    return ((2-sq(e))*F).a>C.b && ((2-sq(1-e))*F).b<C.a;
  };
  if(incompatible(a+b))return 3;
  if(100*x.b<=204*N && 100*y.b<=57*N && 100*z.a>=43*N
    && incompatible(a+N/4))return 4;
  return 0;
}
bool check(Z p,Z h,Z q,Z s,int swap,int level) {
  ++nodes;top=max(top,level);
  int k=rule(I(p,p+s),I(h,h+s),I(q,q+s),swap);
  if(k){++pass[k];return true;}
  if(s<=1 || nodes>200000000){
    cerr<<"unresolved "<<swap<<" "<<p<<" "<<h<<" "<<q<<" width "<<s<<" / "<<N<<"\n";
    return false;
  }
  s/=2;
  for(int i=0;i<8;++i)
    if(!check(p+(i&1)*s,h+((i>>1)&1)*s,q+(i>>2)*s,s,swap,level+1))return false;
  return true;
}
int main(){
  for(int swap:{0,1}){
    nodes=0;top=0;fill(pass,pass+5,0);
    if(!check(0,0,0,N,swap,0))return 1;
    cout<<"swap="<<swap<<" boxes="<<nodes<<" depth="<<top<<" by rule";
    for(int i=1;i<5;i++)cout<<" "<<pass[i];
    cout<<"\n";
  }
  cout<<"PASS\n";
}
