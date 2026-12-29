#pragma once
#include "roots.hpp"
using X3=array<I,3>;
using Box=array<I,4>;
X3 e0={1,1,1},e1={1,-1,-1},e2={-1,1,-1},e3={-1,-1,1};
X3 ar[]={e0,e1,e2,e3};
X3 operator+(X3 a,X3 b){for(int i=0;i<3;i++)a[i]=a[i]+b[i];return a;}
X3 operator-(X3 a,X3 b){for(int i=0;i<3;i++)a[i]=a[i]-b[i];return a;}
X3 operator*(I t,X3 a){for(int i=0;i<3;i++)a[i]=t*a[i];return a;}
I dot(X3 x,X3 y){return x[0]*y[0]+x[1]*y[1]+x[2]*y[2];}
X3 cross(X3 x,X3 y){return {x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]};}
long long nodes,leaves[100];int dep;
void show(I t){printf("[%.8f,%.8f] ",t.l/double(N),t.h/double(N));}
const I D0=point(29*N/32);
using Vec4=array<I,4>;
const I H=point(N/2), eta=1-D0;
I pos(I a){return upper(0,a);}
I sum(Vec4 a){return a[0]+a[1]+a[2]+a[3];}
I dot(Vec4 a,Vec4 b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3];}
I norm2(I a,I b,I c){return (sq(a+b+c)+sq(a)+sq(b)+sq(c)).half();}
I two(I a,I b){return sq(a)+sq(b)+a*b;}
bool tighten(Vec4& A,Vec4 v,I m){
 // imposes v.A>=m, exploiting sum A=1
 array<int,4> ord=id;
 sort(ord.begin(),ord.end(),[&](int i,int j){return v[i].h>v[j].h;});
 Z up=N,down=-N;
 W d=-W(m.l)*N;
 for(int i:id){up-=A[i].l;down+=A[i].h;d+=W(v[i].h)*A[i].l;}
 if(up<0||down<0)return false;
 int mid=ord[0];
 for(int i:ord){
   Z a=min(up,A[i].h-A[i].l); d+=W(v[i].h)*a;up-=a;
   mid=i;if(!up)break;
 }
 if(d<0)return false;
 Z s=v[mid].h;
 for(int i:id){
    Z gap=v[i].h-s;
    if(W(abs(gap))*(A[i].h-A[i].l)<=d)continue;
    if(gap>0)A[i].l=A[i].h-Z((d+gap-1)/gap);
    if(gap<0)A[i].h=A[i].l+Z((d-gap-1)/(-gap));
 }
 return true;
}
struct Cuts{
 Vec4 r[128]; I m[128];int n=0;
 void add(Vec4 v,I t=0){assert(n<128);r[n]=v;m[n++]=t;}
 bool cut(Vec4& a,int nstep){
   for(int k=0;k<nstep;k++){
     // First use the box. Later passes also impose sum=1.
     for(int j=-1;j<n;j++){
       if(j<0){
         I y=sum(a);
         if(y.l>N||y.h<N)return false;
         for(int i:id){
           a[i]={max(a[i].l,a[i].h+N-y.h),min(a[i].h,a[i].l+N-y.l)};
         }
         continue;
       }
       auto row=r[j]; if(k>0){if(!tighten(a,row,m[j]))return false; continue;}
       I d=dot(row,a)-m[j];
       if(d.h<0)return false;
       if(d.l>=0)continue;
       for(int i:id){
         Z p=row[i].h;
         if(p>0)a[i].l=max(a[i].l,a[i].h-Z((W(N)*d.h+p-1)/p));
         if(p<0)a[i].h=min(a[i].h,a[i].l+Z((W(N)*d.h-p-1)/(-p)));
       }
     }
   }
   return true;
 }
};
Vec4 v[4],R[4],RH,RG;
Vec4 A;
Cuts C;
int i1,i2;
// Columns of the proper rotation, inverse coordinates of basal directions.
int prepare(Box q){
 Box P; I delta=0;
 for(int i:id){P[i]=point((q[i].h+q[i].l)/2);delta=delta+sq(q[i]-P[i]);}
 I w=P[0];X3 u={P[1],P[2],P[3]};
 I den=sq(w)+sq(u[0])+sq(u[1])+sq(u[2]);
 I rden=sq(q[0])+sq(q[1])+sq(q[2])+sq(q[3]);
 I h2=delta*reciprocal(rden),hh=rt(h2);
 auto rot=[&](X3 a){
  return (2*sq(w)-den)*a+2*dot(a,u)*u+2*w*cross(u,a);
 };
 I div=reciprocal(4*den);
 auto l=[&](I a){
   I t=2*hh*rt(I(3).half()-sq(a))+I(5).half()*h2;
   return I(max(-5*N/4,a.l-t.h),min(5*N/4,a.h+t.h));
 };

 for(int i:{1,2,3}){
  auto x=rot(ar[i]),y=rot(ar[i]-ar[0]);

  for(int g:id)v[i][g]=l(dot(ar[g],y)*div);
  v[i][1].h=min(v[i][1].h,N/8);v[i][0].l=max(v[i][0].l,-N/8);
  if(v[i][1].h<v[i][1].l||v[i][0].h<v[i][0].l)return 1;
  for(int g:id)R[i][g]=l(dot(ar[g]-ar[3],x)*div);
  I h=l(dot(e0-e1,x)*div),k=l(dot(e0-e2,x)*div);
  if(h.h<0)return 1;
  RH[i]=pos(h);RG[i]=k;
 }
 return 0;
}

