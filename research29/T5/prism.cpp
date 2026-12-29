#include "rotbox.hpp"
I LL=point(69*N/64),lo=point(N/2);
long long nd[20];int md;
int test(Box q){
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
 Vec4 V[4],U[4];I r=0,s=0,t=lo,x=LL,y=LL;
 for(int i:{1,2,3}){
   X3 b=rot(ar[i]),a=rot(ar[i]-ar[0]);
   for(int j:{1,2,3}){V[i][j]=l(dot(ar[j],a)*div);U[i][j]=l(dot(ar[j]-ar[0],b)*div);}
   r=upper(r,-V[i][1]);s=upper(s,-V[i][2]);t=upper(t,-V[i][3]);
   x=lower(x,LL-V[i][1]-2*third*V[i][3]);y=lower(y,LL-V[i][2]-2*third*V[i][3]);
 }
 I r1=x-2*third*t,s1=y-2*third*t,t1=I(3).half()*lower(x-r,y-s);
 if(r1.h<r.l||s1.h<s.l||t1.h<t.l)return 1;
 Vec4 C={0,I(r.l,r1.h),I(s.l,s1.h),I(t.l,t1.h)};
 for(int i:{1,2,3})if(dot(C,U[i]).l>0)return 2;
 I a=point(t.l),b=point(t1.h);
 auto f=[&](I z){return norm2(x-2*third*z,y-2*third*z,z);};
 if(max(f(a).h,f(b).h)*9<16*N)return 3;
 return 0;
}
void rec(Box q,int i){
 ++nodes;md=max(md,i);int k=test(q);
 if(k){nd[k]++;return;}
 if(none_of(id.begin(),id.end(),[&](int j){return q[j].h-q[j].l>1024;})||nodes>20000000){
   for(auto a:q)show(a);printf(" dep%d nodes%lld\n",i,nodes);exit(1);
 }
 int j=0;for(int l:{1,2,3})if(q[l].h-q[l].l>q[j].h-q[j].l)j=l;
 I t=q[j];Z m=(t.h+t.l)/2;q[j].h=m;rec(q,i+1);q[j]={m,t.h};rec(q,i+1);
}
int main(){
 for(int i:id){Box q;q.fill({-N,N});q[i]=1;rec(q,0);}
 assert(nodes==2*(nd[1]+nd[2]+nd[3])-4);
 printf("nodes %lld dep%d cuts %lld %lld %lld\n",nodes,md,nd[1],nd[2],nd[3]);
}
