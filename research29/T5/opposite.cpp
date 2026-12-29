#include "rotbox.hpp"
// A corner containing the two midpoints and fitting the three arms.
// No assumption that h=e0-e1 is in the cone.
long long verdict[4];
const I hmax=point(N/32), dmax=point(7*N/8);
int check(Box q){
 Box P;I delta=0;
 for(int i:id){P[i]=point((q[i].l+q[i].h)/2);delta=delta+sq(q[i]-P[i]);}
 I w=P[0]; X3 u={P[1],P[2],P[3]};
 I den=sq(w)+sq(u[0])+sq(u[1])+sq(u[2]);
 I rden=sq(q[0])+sq(q[1])+sq(q[2])+sq(q[3]);
 I rad=I(5).half()*rt(delta*reciprocal(rden));
 auto rot=[&](X3 a){
  return (2*sq(w)-den)*a+2*dot(a,u)*u+2*w*cross(u,a);
 };
 I div=reciprocal(4*den);
 auto l=[&](I a){return I(a.l-rad.h,a.h+rad.h);};
 I t={13*N/16,dmax.h},v={0,hmax.h};
 I c2=0,c3=0;
 for(int i:{1,2,3}){
   X3 x=rot(ar[i]),y=rot(ar[i]-ar[0]);
   I A=l(dot(e1-e0,x)*div);
   I B=l(dot(e2-e0,x)*div)-H*A;
   I C=l(dot(e3-e0,x)*div)-H*A;
   I L=lower(B,C);
   if((H*t*A-v*L).h<0)return 1;
   if((H*t*A+H*(B+C)-v*L).h<0)return 2;
   c2=upper(c2,-l(dot(e2,y)*div));
   c3=upper(c3,-l(dot(e3,y)*div));
 }
 if(((1-dmax)*(c2+c3)).l>hmax.h)return 3;
 return 0;
}
void visit(Box q,int level){
 ++nodes;dep=max(dep,level);
 int j=check(q);
 if(j){verdict[j]++;return;}
 if(level>40||nodes>10000000){
   for(auto p:q)show(p);printf("unsolved %lld depth %d\n",nodes,level);exit(1);
 }
 int i=0;for(int j:{1,2,3})if(q[j].h-q[j].l>q[i].h-q[i].l)i=j;
 I r=q[i];Z m=(r.l+r.h)/2;
 q[i].h=m;visit(q,level+1);q[i]={m,r.h};visit(q,level+1);
}
int main(){
 for(int i:id){
   Box q;q.fill({-N,N});q[i]=1;
   long long b=nodes;visit(q,0);
   printf("chart %d boxes %lld\n",i,nodes-b);
 }
 assert(2*(verdict[1]+verdict[2]+verdict[3])==nodes+4);
 printf("boxes %lld depth %d cuts %lld %lld %lld open 0\n",nodes,dep,verdict[1],verdict[2],verdict[3]);
}
