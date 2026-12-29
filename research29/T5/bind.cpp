#include "rotbox.hpp"
// X=fB, a<b<c.
int prep(Box q){
 if(prepare(q))return 1;
 // A cyclic relabeling preserves handedness. Column 3 maximizes RH.
 if(RH[3].h<max(RH[1].l,RH[2].l))return 1;
 I L[4]={};
 for(int i:{1,2,3}){
  I h=RH[i],k=RG[i];
  for(int g:id)L[g]=upper(L[g],-v[i][g]*eta);
  C.add({-h,h-k,k,0});
 }
 for(int g:id){
  A[g]={L[g].l,N};
 }
 C.add({-1,1,0,0});
 C.add({0,-1,1,0});
 C.add({0,1,0,-1});
 if(!C.cut(A,4))return 2;
 if(A[1].l>N/2||A[0].l>N/3||A[3].l>N/3)return 3;
 A[1].h=min(A[1].h,N/2);A[0].h=min(A[0].h,N/3+1);A[3].h=min(A[3].h,N/3+1);
 auto [a,b,c,e]=A;
 I dmax=lower(sq(D0),sq(1-e)-b*(1-b-e)-a*c);
 if(dmax.h<4*N/9)return 4;
 return 0;
}
long long bnodes=0;
int checkB(Vec4& X,Vec4& b0,int level,int limit){
 ++bnodes;assert(bnodes<=1000000000LL);
 auto &x=b0[1],&y=b0[2],&z=b0[3],&w=b0[0];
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
    for(int i:{1,2,3})
        X[g].l=max(X[g].l,(-v[i][g]*lower(1-rt(d2),rt(d2).half().half())).l);
    if(X[g].l>X[g].h)return 5;
 }
 I rlow=lower(1-rt(d2),(1-e).half().half());
 I rtest=1-rt(d2);
 I ee=norm2(a,b,c)+sq(rtest)-rtest*(1-e+a);
 if((sq(b-a+rtest)-ee).h<0||ee.l>d2.h)rlow=rtest;
 for(int g:id){
    I zz[3];
    for(int i:{1,2,3}){
       X[g].l=max(X[g].l,(-rlow*v[i][g]).l);
       zz[i-1]=-rtest*v[i][g];
    }
    X[g].l=max({X[g].l,min(zz[0].l,zz[1].l),min(zz[1].l,zz[2].l),min(zz[0].l,zz[2].l)});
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
 I t=pos(b-a),u=pos(c-b);
 auto dist=[](Vec4 a,Vec4 b){I s=0;for(int i:id)s=s+sq(a[i]-b[i]);return s.half();};
 auto checkD=[&](Vec4 W){
    I r=dist(X,W),h=dist(Y,W);
    if(r.l>d2.h||h.l>d2.h)return false;
    if(!capangle(d2,r,h)||!capangle(d2,h,r))return false;
    if((W[0]-W[1]+t).h<rt(r).l)return false;
    I sx=0;
    for(int i:{1,2,3}){
      I t=0;
      for(int j:{0,1,2})t=t+R[i][j]*(W[j]-X[j]);
      if(t.h<0)return false;
      sx=sx+pos(t);
    }
    return sx.l<=N;
 };
 Vec4 Q={b,a,c,e},T={c,a,b,e};
 // From equal E rays and the volume cap at both endpoints.
 I r=1-RR;
 I sY=norm2(a,b,c)+sq(r)-r*(1-e+a);
 if((sq(t+r)-sY).h>=0&&sY.l<=d2.h)r=lower(1-RR,(1-e).half().half());
 I den=m-r;
 if(den.l>N/8){
   I term=0;I dist0[4],weight[4];
   for(int i:{1,2,3}){
      int j=i%3+1,k=j%3+1;
      I d=rt((sq(b0[i]-r)+sq(b0[j])+sq(b0[k])+sq(m-r)).half());
      dist0[i]=d;weight[i]=point((b0[i]*d).l);term=term+b0[i]*d;
   }
   auto over=[&](I s){
     if(s.l>N)return true;
     return (rt((m+x)*(m+y)*(m+z))+rt(s*(3*sq(s)-d2))-rt(40*d2)*d2).l>0;
   };
   I sb=upper(RR,term*reciprocal(den));
   if(over(sb))return 15;
   if(RR.l<3*N/4){
     I f[4]={};
     for(int i:{1,2,3}){
        int j=i%3+1,k=j%3+1;
        I a=dist0[j],b=dist0[k];
        I d=2*a*b;
        if(d.l<=N/8)continue;
        I co=(sq(a)+sq(b)-sq(r))*reciprocal(d);
        if(co.h<N/2||co.l>N)return 19;
        auto val=[&](I q){return pos(q+rt((1-sq(q))*third)-1);};
        f[i]=lower(val(point(max(N/2,co.l))),val(point(min(N,co.h))));
     }
     I bonus=0;
     for(int i:{1,2,3}){
       int j=i%3+1,k=j%3+1;
       I a=lower(weight[i],weight[j]);
       bonus=upper(bonus,a*f[k]+lower(weight[k],weight[i]-a)*f[j]+lower(weight[k],weight[j]-a)*f[i]);
     }
     if(over(upper(RR,(term+bonus)*reciprocal(den))))return 19;
   }
 }
 I dQ=d2-t*(Y[0]-Y[1]),dT=dist(Y,T);
 if(!capangle(dQ,dT,sq(u)))return 9;
 // A mirror cut through the guaranteed tetrahedron.
 I sx=rt(norm2(a,b,c));
 I rho=upper(lower(1-RR,(1-e).half().half()),lower(1-RR,(sx-t).half()));
 Vec4 forced[3];int nm=0;
 for(int i:{1,2,3}){
   I h=v[i][1]-v[i][2];
   if(h.l>N/8&&(u-h*rho).h<0){
     I tau=pos(u)*reciprocal(h);
     Vec4 w;
     for(int j:id)w[j]=pos(X[j]+tau*v[i][j]);
     swap(w[0],w[2]);
     bool ban=false;
     for(int j:{1,2,3})if(i!=j&&RG[j].h<0&&(t-tau*(v[i][0]-v[i][1])).l>0)ban=true;
     if(ban||!checkD(w)){
       if(norm2(w[0],w[1],w[2]).l>d2.h)return 17;
       forced[nm++]=w;
     }
   }
 }
 if(level<6&&level<limit)return 0;
 auto early=[&](Vec4 R){
   if(norm2(R[0],R[1],R[2]).l<=d2.h)return true;
   for(int i:{0,1,2}){
     Vec4 a=R;swap(a[0],a[i]);bool good=true;
     for(int j:{0,1,2})if(i!=j){
       Vec4 b=a;swap(b[0],b[j]);
       if(!checkD(b)){good=false;break;}
     }
     if(good)return true;
   }
   return false;
 };
 for(int i:{1,2,3}){
    for(I h:{point(N/16),point(N/8),point(3*N/16),point(N/4)}){
       if(h.h>rho.l)break;
       Vec4 P=X;
       for(int g:id)P[g]=pos(P[g]+h*v[i][g]);
       if(!early(P))return 18;
    }
 }
 auto inU=[&](Vec4 p){
    Vec4 U=X;
    for(int g:id){
       for(int i:{1,2,3})U[g]=U[g]+p[i-1]*v[i][g];
       if(U[g].h<0)return false;
       U[g]=pos(U[g]);
    }
    I r=dist({x,y,z,w},p);
    return capangle(r,d2,norm2(p[0],p[1],p[2]))&&capangle(r,dQ,dist(U,Q))&&capangle(r,dT,dist(U,T));
 };
 I l=1-RR;
 int good=0;
 for(int i:{0,1,2}){
    Vec4 r={0,0,0,RR};r[i]=l;
    if(inU(r))good++;
 }
 if(good<2)return 10;
 // three endpoints on an E ray, if Q has m03 then U contains regular tetrahedron side .5
 bool small=false;
 auto width=[&](I B,I W,I dc,I nrm){
    I x=dc*W;I y=B-x;
    for(int k=0;k<=3;k++){
       // 4 V = 3 x^2 -2 k B x + (4k-k^2) B^2
       I s1=3*sq(x)-2*k*B*x+(4*k-k*k)*sq(B);
       int j=3-k;
       I s2=3*sq(y)-2*j*B*y+(4*j-j*j)*sq(B);
       if((sq(W)*nrm-2*lower(s1,s2)).l<=0)return false;
    }
    return true;
 };

 for(int i:{1,2,3})for(int g:id)if(v[i][g].h<0){
    I l=0;
    for(int k:{1,2,3})l=upper(l,v[k][g]);
    if(width(X[g]+l,l-v[i][g],b0[i],I(3).half()))small=true;
 }
 for(int g:id){
   // Width in the sum of two C coefficients.
   for(int i:{1,2,3}){
      int j=i%3+1,k=j%3+1;
      I U=upper(0,v[i][g]),W=U-lower(0,upper(v[j][g],v[k][g]));
      if(v[j][g].h>=0||v[k][g].h>=0)continue;
      // W*(coord_j+coord_k)<=X[g]+U
      I B=X[g]+U,dc=b0[j]+b0[k];
      // width Ray 0.5 tetra required if small.
      if(width(B,W,dc,2))small=true;
   }
 }
 I rp=0;
 if(level>=9||level==limit)
 for(int i:{1,2,3})if(5*b0[i].l>=N){
    int j=i%3+1,k=(i+1)%3+1;
    auto side=[&](int j,int k){
       I y=3;
       for(int g:id){
          if(v[j][g].h>=-N/2)continue;
          auto calc=[&](I lam){
            return X[g]*lam+upper(0,upper(lam*v[j][g]+1,upper(lam*v[i][g]+2*third,lam*v[k][g])));
          };
          y=lower(y,calc(reciprocal(point(-v[j][g].h))));
          if(v[i][g].h<-N/3)y=lower(y,calc(2*third*reciprocal(point(-v[i][g].h))));
       }
       return y;
    };
    I B=upper(side(j,k),side(k,j));
    if(128*B.h<=69*N){
       Z s=max(2*N/5+1,(B.h*64+68)/69);
       if(2*b0[i].l>=s)rp=upper(rp,point(N-s));
    }
 }
 if(rp.l>=N/2)small=true;
 auto rays=[&](I k){
    int n1=0,n2=0;
    for(int i:{0,1,2}){
       Vec4 q={0,0,0,1-k};q[i]=k;
       if(inU(q))n1++;
       if(i!=1&&(i!=2||k.h>=a.l+c.l)&&checkD(q))n2++;
    }
    if(n1==0||n1+n2<3)return 11;
    if(n2<2){
       I dM[3];bool pass=false;
       for(int i:{0,1,2}){
          Vec4 q={0,0,0,1-k};q[i]=k;
          dM[i]=inU(q)?dist(q,{x,y,z,w}):I(-1);
          for(int j=0;j<i;j++)if(capangle(dM[i],dM[j],sq(k)))pass=true;
       }
       if(!pass)return 20;
    }
    return 0;
 };
 if(small){
    if(int z=rays(H))return z;
    if(rp.l>N/2)if(int z=rays(rp))return z;
 }
 if(level<11&&level<limit)return 0;
 // each orbit of C and Y has some image in both restrictions
 bool ymark=false;
 Vec4 dd={x,y,z,w};int dcnt=0;
 for(int i:{0,1,2})for(int j:{0,1,2})if(i!=j){
   int k=3-i-j;
   if(!ymark&&inU({Y[i],Y[j],Y[k],Y[3]}))ymark=true;
   if(checkD({dd[i],dd[j],dd[k],w}))++dcnt;
 }
 if(dcnt==0&&max({x.l,y.l,z.l})>min({x.h,y.h,z.h}))return 12;
 if(dcnt<2&&((x.l>y.h||y.l>x.h)&&(x.l>z.h||z.l>x.h)&&(y.l>z.h||z.l>y.h)))return 12;
 if(!ymark)return 13;
 if(level<16&&level<limit)return 0;
 Vec4 ap, bp;
 ap[3]=1;bp[3]=1;
 for(int i:{0,1,2}){
   ap[i]=pos(t*RH[i+1]);bp[i]=pos(t*RH[i+1]+u*RG[i+1]);
   ap[3]=ap[3]-ap[i];bp[3]=bp[3]-bp[i];
 }
 auto permtest=[&](array<int,3> order){
   Vec4 C0={x,y,z,w};
   auto natural=[&](Vec4 a){Vec4 b=a;for(int i:{0,1,2})b[order[i]]=a[i];return b;};
   auto local=[&](Vec4 a){return Vec4{a[order[0]],a[order[1]],a[order[2]],a[3]};};
   Vec4 c0=natural(C0);
   auto img=[&](Vec4 a){Vec4 U=X;for(int g:id)for(int i:{1,2,3})U[g]=U[g]+a[order[i-1]]*v[i][g];return U;};
   auto inv=[&](Vec4 W){
      Vec4 u;
      u[3]=1;
      for(int i:{1,2,3}){
         I t=0;for(int j:{0,1,2})t=t+R[i][j]*(W[j]-X[j]);
         u[order[i-1]]=t;u[3]=u[3]-pos(t);
      }
      return u;
   };
   auto test=[&](Vec4 p){
     Vec4 q=local(p);
     if(!inU(q))return false;
     I r=dist(q,C0);
     return capangle(r,dQ,dist(q,ap))&&capangle(r,dT,dist(q,bp));
   };
   auto ftest=[&](Vec4 w){
     if(!checkD(w))return false;
     I r=dist(w,Y);
     if(!capangle(r,dQ,dist(w,Q))||!capangle(r,dT,dist(w,T)))return false;
     return test(inv(w));
   };
   auto orb=[&](Vec4 W,bool main){
     for(int i:{0,1,2}){
       Vec4 a=W; swap(a[0],a[i]);
       bool good=true;
       for(int j:{0,1,2})if(j!=i){
         Vec4 q=a; swap(q[0],q[j]);
         if(main){
           if(dist(q,c0).l>0&&!ftest(q))good=false;
         }else if(!test(q)&&!ftest(q))good=false;
       }
       if(good)return true;
     }
     return false;
   };
   for(int j=0;j<nm;j++)if(!test(forced[j]))return false;
   if(!orb(c0,true)||!orb(Y,false))return false;
   if(small){
     for(I k:{H,upper(rp,H)})for(int i:{0,1,2}){
        Vec4 h={0,0,0,1-k};h[i]=k;
        if(!test(h)&&(i==1||!ftest(h)))return false;
     }
   }

   if(!orb(natural(ap),false)||!orb(natural(bp),false))return false;
   for(int i:{0,1,2}){
      Vec4 p={0,0,0,RR};p[i]=l;
      if(!test(p)){
        if(i!=0||!ftest(p))return false;
      }else if(!ftest(p)&&!orb(img(p),false))return false;
   }
   return true;
 };
 array<int,3> perm={0,1,2};
 do{if(permtest(perm))return 0;}while(next_permutation(perm.begin(),perm.end()));
 return 14;
}
constexpr int qrmax=42,brmax=56; int bdepth;
long long stats[100];
int checkRec(Vec4 X,Vec4 b0,int level,int maximum){
 bdepth=max(bdepth,level);
 int j=checkB(X,b0,level,maximum);if(j){stats[j]++;return 1;}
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
void rec(Box q,int lev){
 ++nodes;dep=max(dep,lev);assert(nodes<=100000000);
 C.n=0;
 int r=prep(q);
 if(r){leaves[r]++;return;}
 Vec4 b0={I(0,N/3+1),I(0,N),I(0,N),I(0,N)};
 int z=checkRec(A,b0,0,min(brmax,max(4,lev*2-28)));
 if(z){leaves[10]++;return;}
 if(lev>=qrmax){
    fprintf(stderr,"Unresolved orientation\n");
    for(I a:q)show(a);
    puts("");exit(1);
 }
 int i=0;for(int k:{1,2,3})if(q[k].h-q[k].l>q[i].h-q[i].l)i=k;
 I t=q[i];Z m=(t.l+t.h)/2;
 q[i].h=m;rec(q,lev+1);
 q[i]={m,t.h};rec(q,lev+1);
}
int main(int argc,char **argv){
 assert(argc==2);
 int part=atoi(argv[1]);assert(0<=part&&part<128);
 int roots=0;
 for(int i:id)for(int x=0;x<32;++x)for(int y=0;y<32;++y)for(int z=0;z<32;++z){
   if((37*i+11*x+47*y+71*z)%128!=part)continue;
   Box q;
   int k=0,off[]={x,y,z};
   for(int j:id){
     if(j==i)q[j]=1;
     else{
       Z lo=(off[k++]-16)*(N/16);
       q[j]={lo,lo+N/16};
     }
   }
   ++roots;rec(q,15);
 }
 long long count=0;
 for(int i=1;i<=10;i++)count+=leaves[i];
 assert(nodes==2*count-roots);
 printf("%d %d %lld %d %lld %d",part,roots,nodes,dep,bnodes,bdepth);
 for(int i:{1,2,3,4,10})printf(" %lld",leaves[i]);
 for(int i=1;i<=20;i++)printf(" %lld",stats[i]);
 puts("");
}
