#include "rotbox.hpp"
// X=fA, a<b<c. See attach.md. Column i1 corresponds to Q's first ray.
int prep(Box q,int j){
 if(prepare(q))return 1;
 i1=j;i2=3-j;
 I L[4]={};
 for(int i:{1,2,3}){
  I h=RH[i],k=RG[i];
  for(int g:id)L[g]=upper(L[g],-v[i][g]*(i==3?eta:H));
  C.add({-h,h-k,k,0});
 }
 for(int g:id){
  A[g]={L[g].l,N};
 }
 C.add({-1,1,0,0});
 C.add({0,-1,1,0});
 C.add({0,1,0,-1});
 for(int g:id){
   Vec4 z={v[i2][g],0,v[i1][g],v[3][g]};
   z[g]=z[g]+1;
   C.add(z);
 }
 if(!C.cut(A,4))return 2;
 if(A[1].l>N/2||A[0].l>N/3||A[3].l>N/3)return 3;
 A[1].h=min(A[1].h,N/2);A[0].h=min(A[0].h,N/3+1);A[3].h=min(A[3].h,N/3+1);
 auto [a,b,c,e]=A;
 I dmax=lower(sq(D0),sq(1-e)-b*(1-b-e)-a*c);
 if(dmax.h<4*N/9)return 4;
 return 0;
}
long long bnodes=0;
int checkB(Vec4& X,Vec4& b0){
 ++bnodes;assert(bnodes<=300000000);
 auto &x=b0[i1],&y=b0[i2],&z=b0[3],&w=b0[0];
 auto &a=X[0],&b=X[1],&c=X[2],&e=X[3];
 I S=sum(b0);
 if(S.l>N||S.h<N)return 1;
 for(int i:id)b0[i]={max(b0[i].l,b0[i].h+N-S.h),min(b0[i].h,b0[i].l+N-S.l)};
 for(int g:id)if(!tighten(b0,{0,v[1][g],v[2][g],v[3][g]},-X[g]))return 5;
 if(!tighten(b0,{0,v[1][3],v[2][3],v[3][3]},0))return 5;
 I m=1-w;
 I d2=lower(lower(sq(D0),sq(1-e)-b*(1-b-e)-a*c),
     lower(sq(m),(sq(m)+sq(x)+sq(y)+sq(z)).half()));
 d2.l=max({4*N/9,norm2(a,c,e).l,two(c-b,b-a).l,(sq(m)+sq(x)+sq(y)+sq(z)).half().l});
 if(d2.h<d2.l)return 2;
 Vec4 Vx,Y;
 for(int g:id){
    I t=0;
    for(int i:{1,2,3})t=t+v[i][g]*b0[i];
    for(int i:{1,2,3}){
      I u=point(v[i][g].l);
      I a=m*u;
      for(int k:{1,2,3})a=a+(v[k][g]-u)*b0[k];
      t=meet(t,a);
    }
    Vx[g]=t;
    if(t.h+X[g].h<0)return 5;
    X[g].l=max(X[g].l,-t.h);
    X[g].l=max(X[g].l,(-v[3][g]*(1-rt(d2))).l);
    if(X[g].l>X[g].h)return 5;
 }
 if(!C.cut(X,2))return 6;
 for(int g:id)Y[g]=pos(X[g]+Vx[g]);
 I sy=sum(Y); if(sy.l>N||sy.h<N)return 7;
 for(int g:id)Y[g]={max(Y[g].l,Y[g].h+N-sy.h),min(Y[g].h,Y[g].l+N-sy.l)};
 I RR=rt(d2);
 // (a+S) Y0 <= |EX|^2
 if(((1-e+a)*Y[0]-sq(1-e)+a*(b+c)+b*c).l>0)return 16;
 for(int g:{0,1,2})if((1-Y[3]+Y[g]-2*RR).l>0)return 16;
 if(norm2(Y[0],Y[1],Y[2]).l>d2.h)return 7;
 if(((Y[0]+Y[1]+Y[2])*(1-e)+Y[0]*a+Y[1]*b+Y[2]*c-(sq(1-e)-a*(b+c)-b*c)).l>0)return 16;
 if((norm2(a,b,c)+(b-a)*(-Vx[0])+(a+2*b+c)*(-Vx[3])+(c-b)*Vx[2]).l>0)return 8;
 auto sharp=[&](I u,I t){
    // same quantity, enclose by intersection (negative sentinel if disjoint, caller can reject)
    if(u.l>t.h||t.l>u.h)return I(-1);
    return meet(u,t);
 };
 auto mid=[&](int i){
    return sharp(d2+H*H-H*(m+b0[i]),(sq(w-H)+sq(b0[i]-H)+sq(b0[3])+sq(b0[3-i])).half());
 };
 auto capangle=[&](I u,I t,I L2){
   if(u.h<0||t.h<0)return false;
   u=pos(u);t=pos(t);
   if(upper(u,t).h<L2.l)return false;
   for(Z i:{u.l,u.h})for(Z j:{t.l,t.h}){
     W l=i+j-L2.l;
     if(l>=0&&l*l>=W(i)*j)return true;
   }
   return false;
 };
 const I t=b-a;
 for(int i:{1,2}){
    I dM=mid(i);
    I dr=sharp(d2-t*(Y[0]-Y[1]),(sq(Y[0]-b)+sq(Y[1]-a)+sq(Y[2]-c)+sq(Vx[3])).half());
    dr=sharp(dr,(sq(b0[1]-RH[1]*t)+sq(b0[2]-RH[2]*t)+sq(b0[3]-RH[3]*t)+sq(m-(RH[1]+RH[2]+RH[3])*t)).half());
    I dif=upper(1,v[i][0]-v[i][1]);
    I l=H*H+sq(t)-H*t*dif; l=upper(l,sq(H-t)+H*t*(2-dif));
    if(!capangle(dr,dM,l))return 10;
    I dz=sharp(d2+norm2(c,a,e)-c*(m+x)-a*(m+y)-e*(m+z),(sq(w-b)+sq(c-x)+sq(a-y)+sq(e-z)).half());
    if(!capangle(dz,dM,norm2(c-(i==i1?H:I(0)),a-(i==i2?H:I(0)),e)))return 13;
 }
 if(!capangle(mid(1),mid(2),H*H))return 14;
 I shortL=1-RR;
 I disS=(sq(w-RR)+sq(x)+sq(y)+sq(z-shortL)).half();
 for(int i:{1,2})if(!capangle(mid(i),disS,two(H,-shortL)))return 17;
 // Height at C from three mandatory marks g P_i.
 I j=2*reciprocal(2*upper(shortL,eta));
 I r1=rt(mid(i1)),r2=rt(mid(i2)),rs=rt(disS),l=m+lower(lower(x,y),z);

 I loss=d2-norm2(Y[0],Y[1],Y[2]);
 if(loss.h<0)return 22;
 auto heightcut=[&](I M){
    M=point(M.h);
    return (2*x*(r1-M)+2*y*(r2-M)+j*z*(rs-M)+M).l>0;
 };
 if(heightcut(1))return 22;
 for(I h:{point(N/32),point(N/16),point(N/8),point(N/4)}){
   if((sq(h)-h*l+loss).h<0&&(d2-l*RR+loss).h<0&&heightcut(1-Y[3]+I(5).half().half()*h))return 22;
 }
 auto isMark=[&](Vec4 P){
    I dis=(sq(w-P[0])+sq(x-P[1])+sq(y-P[2])+sq(z-P[3])).half();
    for(int i:{1,2}){
      Vec4 t=P;t[i]=t[i]-H;t[0]=t[0]-H;
      if(!capangle(mid(i),dis,(sq(t[0])+sq(t[1])+sq(t[2])+sq(t[3])).half()))return false;
    }
    return capangle(dis,disS,(sq(P[0]-RR)+sq(P[1])+sq(P[2])+sq(P[3]-shortL)).half());
 };
 if(!isMark({b,c,a,e}))return 17;
 if(4*d2.h<3*N){
   I l=RR*reciprocal(root3),s=1-2*l;
   if(!isMark({l,l,0,s})||!isMark({l,0,l,s}))return 20;
   for(int i:{1,2}){
      for(int g:id){
         I t=lower(v[i][g]*l+v[3][g]*s,
              H*v[i][g]+s*(v[3][g]-H*v[i][g]));
         if(t.h+X[g].h<0)return 20;
      }
   }
 }
 auto inD=[&](Vec4 W){
   I sx=0;
   for(int i:{1,2,3}){
      I t=0;
      for(int j:{0,1,2})t=t+R[i][j]*(W[j]-X[j]);
      if(t.h<0)return false;
      sx=sx+pos(t);
   }
   return sx.l<=N;
 };
 auto noQ=[&](Vec4 P){
   if((sq(P[0]-1)+sq(P[1])+sq(P[2])+sq(P[3])).half().l>d2.h)return true;
   for(int g:id)if((X[g]+v[i1][g]*P[1]+v[i2][g]*P[2]+v[3][g]*P[3]).h<0)return true;
   return !isMark(P);
 };
 for(I s:{point(N/16),point(N/8),point(N/4),point(3*N/16)}){
   for(I p:{I(0),s}){
     I u=(1-p-s).half();
     if(norm2(u,u,p).l<=d2.h)continue;
     Vec4 P={u,u,p,s};
     for(int i:{1,2}){
       if(i==2)swap(P[1],P[2]);
       Vec4 O=P;swap(O[0],O[3-i]);
       if(noQ(P)&&noQ(O)&&!inD(P))return 19;
     }
   }
 }
 if(3*d2.h<2*N&&!inD({third,third,third,0})&&!isMark({third,third,third,0}))return 18;
 auto orbit=[&](Vec4 Z){
   if(norm2(Z[0],Z[1],Z[2]).l<=d2.h)return true;
   auto inQ=[&](Vec4 T){
     if(norm2(T[1],T[2],T[3]).l>d2.h)return false;
     for(int i:id)if((X[i]+T[1]*v[i2][i]+T[2]*v[i1][i]+T[3]*v[3][i]).h<0)return false;
     return true;
   };
   for(int i:{0,1,2}){
     Vec4 T=Z;swap(T[0],T[i]);
     if(!inQ(T))continue;
     bool okay=true;
     for(int j:{0,1,2})if(j!=i){
        Vec4 U=T;swap(U[0],U[j]);if(!inD(U))okay=false;
     }
     if(okay)return true;
   }
   // when all six marked, no Q point required
   for(int j:{1,2}){
      Vec4 U=Z;swap(U[0],U[j]);if(!inD(U))return false;
   }
   return true;
 };
 for(int i:{i1,i2,0}){
     Vec4 T;
     for(int j:id)T[j]=pos(X[j]+(i?H*v[i][j]:c*v[i1][j]+a*v[i2][j]+e*v[3][j]));
     if(!orbit(T))return 12;
 }
 if(x.h<y.l||y.h<x.l){
   Vec4 P[3]={{w,y,x,z},{y,w,x,z},{x,y,w,z}};
   bool mandatory[3];
   for(int i:{0,1,2})mandatory[i]=!inD(P[i]);
   I l=m+lower(lower(x,y),z),h=z-w;
   for(int i:{0,1,2})if(mandatory[i]){
     if(h.h<0)return 9;
     for(int j=0;j<i;j++)if(mandatory[j]){
       I a=rt((sq(P[i][0]-P[j][0])+sq(P[i][1]-P[j][1])+sq(P[i][2]-P[j][2])).half());
       if((a-RR).l>0||((sq(a)-l*a+h).h<0&&(d2-l*RR+h).h<0))return 21;
     }
   }
 }
 return 0;
}
long long stats[100];
int checkRec(Vec4 X,Vec4 b0,int level,int maximum){
 int j=checkB(X,b0);if(j){stats[j]++;return 1;}
 if(level>=maximum)return 0;
 int m=1;
 for(int i:{0,2,3})if((i?3:2)*(b0[i].h-b0[i].l)>(m?3:2)*(b0[m].h-b0[m].l))m=i;
 int e=1;for(int i:{0,2,3})if(X[i].h-X[i].l>X[e].h-X[e].l)e=i;
 if(X[e].h-X[e].l>2*(b0[m].h-b0[m].l)){
   I u=X[e];Z t=(u.l+u.h)/2;
   X[e].h=t;int y=checkRec(X,b0,level+1,maximum);if(y<=0)return y;
   X[e]={t,u.h};return checkRec(X,b0,level+1,maximum);
 }
 I z=b0[m];Z p=(z.l+z.h)/2;
 b0[m].h=p;int a=checkRec(X,b0,level+1,maximum);if(a<=0)return a;
 b0[m]={p,z.h};return checkRec(X,b0,level+1,maximum);
}
void rec(Box q,int lev,int j){
 ++nodes;dep=max(dep,lev);
 C.n=0;
 int r=prep(q,j);
 if(r){leaves[r]++;return;}
 if(lev>=15){
    Vec4 b0={I(0,N/3+1),I(0,N),I(0,N),I(0,N)};
    int z=checkRec(A,b0,0,min(48,max(4,lev*2-28)));
    if(z){leaves[10]++;return;}
 }
 assert(lev<39);
 int i=0;for(int k:{1,2,3})if(q[k].h-q[k].l>q[i].h-q[i].l)i=k;
 I t=q[i];Z m=(t.l+t.h)/2;
 q[i].h=m;rec(q,lev+1,j);
 q[i]={m,t.h};rec(q,lev+1,j);
}
int main(){
 for(int i=0;i<4;i++)for(int j:{1,2}){
   Box q;
   q.fill({-N,N});q[i]=1;
   long long start=nodes,bstart=bnodes;
   rec(q,0,j);
   printf("chart %d perm %d orientation %lld position %lld\n",i,j,nodes-start,bnodes-bstart);
   fflush(stdout);
 }
 long long sum=0;
 for(int i=1;i<=10;i++)sum+=leaves[i];
 assert(nodes==2*sum-8);
 printf("orientation %lld depth %d position %lld depth <=48 open 0\n",nodes,dep,bnodes);
 printf("orientation verdict");for(int i=1;i<=10;i++)printf(" %lld",leaves[i]);puts("");
 printf("position cuts");for(int i=1;i<=22;i++)printf(" %lld",stats[i]);puts("");
}
