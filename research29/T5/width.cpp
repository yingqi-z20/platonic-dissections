#include "roots.hpp"
// Quaternion charts for the X=fB, X_1=X_2 case. See width.md.
// t_i and b are multiplied by the same positive factor 4 |q|^2.
using X3=array<I,3>;
using Box=array<I,4>;
X3 e0={1,1,1},e1={1,-1,-1},e2={-1,1,-1},e3={-1,-1,1};
X3 ar[]={e0,e1,e2,e3};
X3 operator+(X3 a,X3 b){for(int i=0;i<3;i++)a[i]=a[i]+b[i];return a;}
X3 operator-(X3 a,X3 b){for(int i=0;i<3;i++)a[i]=a[i]-b[i];return a;}
X3 operator*(I t,X3 a){for(int i=0;i<3;i++)a[i]=t*a[i];return a;}
I dot(X3 x,X3 y){return x[0]*y[0]+x[1]*y[1]+x[2]*y[2];}
X3 cross(X3 x,X3 y){return {x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]};}
long long nodes,leaves[10];int dep;
void show(I t){printf("[%.8f,%.8f] ",t.l/double(N),t.h/double(N));}
I prod3(I a){return a*sq(a);}
int reject(Box q){
 I w=q[0];X3 u={q[1],q[2],q[3]};
 I den=sq(w)+sq(u[0])+sq(u[1])+sq(u[2]);
 auto rot=[&](X3 a){
  return (2*sq(w)-den)*a+2*dot(a,u)*u+2*w*cross(u,a);
 };
 I t[4],b=den*2,c=den*3;
 for(int i:{1,2,3}){
  X3 r=rot(ar[i]-ar[0]);
  if(dot(e2-e1,r).h<0||dot(e0-e1,rot(ar[i])).h<0)return 1;
  t[i]=-dot(e1,r);
  c=lower(c,3*den+dot(e3,r).half().half());
  b=lower(b,2*den+dot(e3,r).half().half().half().half());
 }
 if(b.h<0)return 2;
 // For any nonnegative ray weights q, the support condition gives F.q >=0.
 // Coefficients f from maximizing u over [0,1] very coarsely.
 I f[4];bool front=true;
 c=upper(c,2*den);
 for(int i:{1,2,3}){
  I v0=dot(e0,rot(ar[i]-ar[0])),v3=dot(e3,rot(ar[i]-ar[0]));
  if(v0.l<=0)front=false;
  f[i]=v0+3*v3-3*t[i]+upper(0,v3-v0-2*t[i])+upper(0,-t[i]);
 }
 auto pass=[&](int i,int j,I x,I y){
  // true if this test ray is impossible
  I z=x*t[i]+y*t[j];
  return z.l>0 && (sq(z)-sq(c)*(sq(x)+sq(y)+x*y)).l>0;
 };
 bool good=true;
 for(int i:{1,2,3})if(f[i].h>=0){
  if(!pass(i,i,I(1),I(0)))good=false;
  for(int j:{1,2,3})if(f[j].h<0 && !pass(i,j,point(-f[j].h),point(f[i].h)))good=false;
 }
 if(good)return 4;
 I d=t[1]*t[2]*t[3];
 if(min({t[1].l,t[2].l,t[3].l})<=0)return 0;
 I loss=5*prod3(b)-d;
 if(loss.h<0)return 3;
 if(front)for(int i:{1,2,3})if((3*sq(t[i])-16*sq(b)).l>0)return 5;
 return 0;
}
void cover(Box q,int level){
 ++nodes;dep=max(dep,level);
 int j=0,r=reject(q);if(r){leaves[r]++;return;}
 for(int i=1;i<4;i++)if(q[i].h-q[i].l>q[j].h-q[j].l)j=i;
 I a=q[j];if(a.h-a.l<=8||nodes>=30000000){
 for(auto v:q)show(v);printf(" nodes %lld dep %d\n",nodes,level);exit(1);}
 Z m=(a.h+a.l)/2;q[j].h=m;cover(q,level+1);q[j]={m,a.h};cover(q,level+1);
}
int main(){
 for(int i=0;i<4;i++){
  Box q;
  q.fill({-N,N});
  q[i]=1;
  long long start=nodes;
  cover(q,0);
  printf("chart %d boxes %lld\n",i,nodes-start);
 }
 long long total=0;
 for(auto v:leaves)total+=v;
 assert(nodes==2*total-4);
 printf("boxes %lld depth %d leaves",nodes,dep);
 for(int i=1;i<=5;i++)printf(" %lld",leaves[i]);
 puts(" open 0");
}
