#include "roots.hpp"
// Upper bound in the c>b branch, either assignment. See deep.md.
// t_i and b are in physical units. The H,G tests use unnormalized quaternions.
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
constexpr Z BITS=15, GRID=Z(1)<<BITS, DIV=N/GRID;
bool smallCap(I b,I t[4]){
 Z m=(b.h+DIV-1)/DIV;
 array<Z,4>x={0,0,0,0};
 for(int k=1;k<=3;k++)x[k]=max((t[k].l-DIV+1)/DIV,-GRID/8);
 sort(x.begin(),x.end());
 for(int k=2;k>=0;k--)x[k]=min(x[k],x[k+1]-1);
 for(auto a:x)assert(abs(a)<2*GRID);
 assert(m>0&&m<GRID);
 W den=1,num=0;
 for(int i=0;i<4;i++)for(int j=0;j<i;j++)den*=x[i]-x[j];
 for(int i=0;i<4;i++)if(x[i]<m){
  W s=1;for(int j=0;j<4;j++)if(i!=j)s*=x[j]-x[i];
  W z=m-x[i];
  num+=(den/s)*z*z*z;
 }
 return 5*num<den;
}
const I D0=point(29*N/32);
int reject(Box q){
 I w=q[0];X3 u={q[1],q[2],q[3]};
 I den=sq(w)+sq(u[0])+sq(u[1])+sq(u[2]);
 auto rot=[&](X3 a){
  return (2*sq(w)-den)*a+2*dot(a,u)*u+2*w*cross(u,a);
 };
 I t[4],H[4],G[4],V=0,div=reciprocal(4*den);
 for(int i:{1,2,3}){
  X3 r=rot(ar[i]-ar[0]);
  H[i]=dot(e0-e1,rot(ar[i]));G[i]=dot(e0-e2,rot(ar[i]));
  if(H[i].h<0)return 1;
  t[i]=-dot(e1,r)*div;
  V=upper(V,-dot(e3,r)*div);
 }
 if(V.l>=N)return 2;
 I z=1-(1-D0)*point(V.l);
 I b=(z-rt(4*sq(D0)-3*sq(z))).half();
 if(b.h<=0)return 2;
 I R=point(76*N/100)-b;
 for(int i:{1,2,3})if((R*G[i]+b*H[i]).h<0)return 3;
 if(smallCap(b,t))return 4;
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
 for(int i=1;i<=4;i++)printf(" %lld",leaves[i]);
 puts(" open 0");
}
