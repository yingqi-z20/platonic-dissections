// Half-turn exchange, q=(01)(23). One of 144 configurations per run.
#include "range.hpp"
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
using namespace std;
struct Tilt {
    S t;I l; // t + alpha*l
    Tilt(S s=0,I y=0):t(s),l(y){}
};
I alpha;
A operator*(Tilt a,A y){
    I coef=a.t.v+alpha*a.l;
    return {a.t*y.x,coef*y.w+a.l*y.x.v,coef*y.b,coef*y.c};
}
using TR=array<Tilt,4>;
V applyR(A t,const TR&x){V y;for(int i:id)y[i]=x[i]*t;return y;}
A prod(const V&x,const TR&y){A a=0;for(int i:id)a=a+y[i]*x[i];return a;}
struct Half:Feasible{
    // Coefficient slots .w,.b,.c correspond to alpha,w,c.
    A w{0,0,1},c{0,0,0,1},e,m,aa,bb;
    V E,tip,B,C;
    Rot U,a,H[4],Ndir,K;
    TR R[4];
    Perm P;
    int j,nj;
    bool ok(){
        for(int i=n-1;i>=0;i--)if(tab[i][0]<0&&tab[i][1]<0&&tab[i][2]<0&&tab[i][3]<0)return false;
        return Feasible::ok();
    }
    void add(A v){
        if(v.x.v.h+(alpha*v.w).h+max({Z(0),v.b.h,v.c.h})/4+1<0 ||
           (v.x.init==0&&v.x.d.h<0&&max({v.w.h,v.b.h,v.c.h})<=0)){
            push({-1,-1,-1,-1});return;
        }
        push(v.row());
    }
    void pos(const V&v){for(int i:id)add(v[i]);}
    V h(const V&y){V z=tip;for(int i:{1,2,3})z=z+applyR(y[i],R[i]);return z;}
    V f(const V&y){
        V z;A sum=0;
        for(int i:{1,2,3}){z[i]=prod(y-tip,R[i]);sum=sum+z[i];}
        A t=-S(1).half().half()*sum;
        z[0]=m+t;for(int i:{1,2,3})z[i]=z[i]+t;return z;
    }
    V tau(const V&y){V z=B;for(int i:{1,2,3})z=z+y[i]*H[i];return z;}
    void base(const V&y){pos(y);pos(tau(y));pos(h(y));}
    void inD(const V&y){pos(f(y));pos(f(go(y,ps)));}
    void inL(const V&x,int pidx){base(go(x,pidx?p:id));}
    void inM(const V&x,int qidx){base(rev(go(x,qidx?ps:id),P));}
    bool setup(int chart,I X,I Y,I z,I minor,int vf,int kf,bool close2,int nmax,int pi){
        nj=nmax;Perm J=id;swap(J[1],J[nj]);
        P={3,0,1,2};for(int i=0;i<pi;i++)next_permutation(P.begin()+1,P.end());
        j=P[1]==2?1:P[2]==2?2:3;
        if(j!=1){
            Perm g=id;swap(g[0],g[5-j]);bool found=false;
            for(Perm x:{id,p})for(Perm y:{id,ps}){
                Perm zz;for(int i:id)zz[i]=x[y[P[i]]];
                if(zz==g)found=true;
            }
            assert(found);
        }
        rho=X;I A0=chart==0?I(1):Y,T=chart==0?Y:chart==1?I(1):I(-1);
        I low=A0*rho;
        if(2*low.l>N)return false;
        I d=(2+sq(z)).half().half(),g=reciprocal(1+d*sq(low));
        I r0=2*A0*g,x0=-2*d*A0*low*g;
        S r(0,2*low*g,r0),x(N,(1-d*sq(low))*g,x0);
        S u=x-r.half(),S0=x+r.half();
        if((u.v-r.v*(1+z.abs()).half()).h<0||W(3)*x.v.h*x.v.h<W(2)*N*N)return false;
        I fac=reciprocal(1+2*sq(rho*T));
        I C0=-4*T*T*rho*fac,F0=2*T*fac;
        U[0]=-S0;U[nj]=u;
        S V1[4];Ndir[0]=0;
        for(int k=1;k<=3;k++){
            int i=J[k],h=k==1?0:k==2?1:-1;
            if(k>1)U[i]=S(0,r.v*(1+h*z).half(),r0*(1+h*z).half());
            a[i]=S0+U[i];
            I dk=k==1?-r0:-A0*(1+a[i].v).half();
            I b=(k==1?0:1)+rho*dk,v=h+z*rho*dk;
            I dK=dk+C0*b+F0*v,dV=z*dk+C0*v-2*F0*b;
            K[i]=S((k==1?0:N),(1+rho*C0)*b+rho*F0*v,dK);
            V1[i]=S(h*N,(1+rho*C0)*v-2*rho*F0*b,dV);
            if(vf<0)V1[i]=-V1[i];
            if(kf<0)K[i]=-K[i];
            Ndir[0]=Ndir[0]-K[i].half();
        }
        for(int i:{1,2,3})Ndir[i]=Ndir[0]+K[i]+K[i];
        I lo(minor.l,minor.l),hi(minor.h,minor.h);
        alpha=I((2*lo*reciprocal(1+sq(lo))).l,(2*hi*reciprocal(1+sq(hi))).h);
        aa=A(1,-minor);bb=A(0,1);if(close2)swap(aa,bb);
        e=aa+bb-1+w+w+c+c;m=1+e;
        E={m,0,0,0};tip={aa+w,w,bb+c,c};B=E+A(1)*U;C=go(B,P);
        n=0;
        add(A(S(1).half())-e);add(m-A(S0));
        add(A(0,1)-A(S(alpha.l,I(alpha.l,alpha.l),0)));
        add(A(S(alpha.h,I(alpha.h,alpha.h),0))-A(0,1));
        for(int i:{1,2,3}){
            for(int k:id)H[i][k]=K[i]*Ndir[k]+(k==0?1:k==i?-1:0);
            S up=close2?V1[i]:a[i],vp=close2?-a[i]:V1[i];
            I du=close2?a[i].v-minor*V1[i].v:V1[i].v-minor*a[i].v;
            I dv=close2?V1[i].v+minor*a[i].v:-a[i].v-minor*V1[i].v;
            R[i]={Tilt(-(up+K[i]).half(),-du.half()),Tilt((up-K[i]).half(),du.half()),
                  Tilt((K[i]+vp).half(),dv.half()),Tilt((K[i]-vp).half(),-dv.half())};
            A l=(i==1&&j==1?S(1).half()*e:e);
            pos(B+l*H[i]);pos(tip+applyR(l,R[i]));
        }
        return true;
    }
    void pointed(int i){
        int l=1+i%3,k=1+l%3;
        if(nj!=i||!((K[l].v.l>0&&K[k].v.l>0)||(K[l].v.h<0&&K[k].v.h<0)))return;
        add(-A(U[0])-m);
        add(A(Ndir[0])); add(-A(Ndir[0]));
    }
    void midD(int i){
        V y=E+B+((i==0?-(bb+c+c):aa+w+w)*Ndir);
        pos(y);
    }
    bool cross(){
        int mark=n;
        V y{S(1).half()*m,0,S(1).half()*m,0},z=go(y,s);
        for(int i=0;i<2;i++){
            n=mark;
            inL(y,i);if(!i)pointed(2);
            if(!ok())continue;
            int keep=n;
            for(int l=0;l<2;l++){
                n=keep;
                inL(z,l);if(!l)pointed(3);
                if(ok()){n=mark;return true;}
            }
        }
        for(int i=0;i<2;i++){
            n=mark;
            inM(y,i);if(i)pointed(int(find(P.begin(),P.end(),1)-P.begin()));
            if(!ok())continue;
            int keep=n;
            for(int l=0;l<3;l++){
                n=keep;
                if(l==2)inD(z);
                else {inM(z,l);if(!l)pointed(int(find(P.begin(),P.end(),0)-P.begin()));}
                if(ok()){n=mark;return true;}
            }
        }
        n=mark;return false;
    }
    bool mid(int a0){
        int keep=n;
        V y{};y[a0]=y[a0+1]=S(1).half()*m;
        for(int i=0;i<=2;i++){
            n=keep;
            if(i==0){base(y);if(a0==0)pointed(1);}
            if(i==1){inM(y,0);if(a0==2)pointed(j);}
            if(i==2)midD(a0);
            if(ok()&&(a0==2?cross():mid(2))){n=keep;return true;}
        }
        n=keep;return false;
    }
    bool orbitC(){
        int mark=n;V y=go(C,p);
        for(int i=0;i<3;i++){
            n=mark;
            if(i==0){add(C[0]-C[1]);add(C[1]-C[0]);}
            if(i==1){add(C[2]-C[3]);inM(y,1);}
            if(i==2)inD(y);
            if(ok()&&mid(0)){n=mark;return true;}
        }
        n=mark;return false;
    }
    bool orbitB(){
        int mark=n;V y=go(B,s);
        for(int i=0;i<3;i++){
            n=mark;
            if(i==0){add(B[2]-B[3]);add(B[3]-B[2]);}
            if(i==1){add(B[1]-B[0]);inL(y,1);}
            if(i==2){inD(y);inD(go(y,p));}
            if(ok()&&orbitC()){n=mark;return true;}
        }
        n=mark;return false;
    }
    bool mirror(int i,int trg){
        int mark=n;A delta=B[0]-B[i];
        for(int sign:{1,-1}){
            n=mark;
            add(S(sign)*delta);
            for(int l:{1,2,3}){
                A length=(l==j||(l==1&&i!=1)?S(1).half()*e:e);
                add(S(sign)*(delta+(H[l][0]-H[l][i])*length));
            }
            if(ok()&&(trg>=0?mirror(trg,-1):orbitB())){n=mark;return true;}
        }
        n=mark;return false;
    }
    bool fixedAxis(){
        // q fixes this probe; the open cap of Y at C cannot contain it.
        V g=go(C,ps),y;
        for(int k:id)y[k]=S(1).half()*(C[k]+g[k])+S(k<2?-1:1).half().half().half()*e;
        V z=tau(rev(y,P));
        int mark=n;
        for(A d:{z[1],z[2],z[3],z[0]-z[1]-1}){
            add(-d);
            if(ok()){n=mark;return true;}
            n=mark;
        }
        return false;
    }
    bool missing(int r){
        // r=0: W in Q; r=1: Z in Y.
        V x=r?rev(go(tip,ps),P):tip;
        V y=r?x:go(x,P);
        V z=go(h(x),r?ps:id);
        int mark=n;
        for(int i:{0,1,2,3,4,5}){
            n=mark;
            if(i<=1)inL(z,i);
            if(i==2)inD(y);
            if(i==3)inL(y,1);
            if(i==4)inM(y,1);
            if(i==5){
                if(!r)inL(y,0);
                else inM(y,0);
            }
            if(ok()){n=mark;return true;}
        }
        n=mark;return false;
    }
    int test(){
        if(!ok())return 2;
        inM(go(tip,s),0);
        if(!ok())return 3;
        if(!cross())return 5;
        int mark=n;
        for(int i:{0,1}){
            n=mark;
            if(!i){base(tip);base(go(tip,s));}
            else inM(go(tip,ps),0);
            if(ok()&&missing(i)&&fixedAxis()&&mirror(1,j==1?-1:5-j))return 0;
        }
        return 4;
    }
};
Half job;
int depth_limit=10,deepest=0;
long long cnt[16],visited,quota=8000000;
int num,chart;
int vf,kf,nmax,pi;
bool choose2;
void dfs(I x,I y,I z,I ang,int depth){
    if(++visited>quota){printf("budget %d %d\n",num,chart);exit(2);}
    deepest=max(deepest,depth);
    if(depth>=2){
        if(!job.setup(chart,x,y,z,ang,vf,kf,choose2,nmax,pi)){++cnt[1];return;}
        int why=job.test();if(why){cnt[why]++;return;}
    }
    if(depth>=depth_limit){
        if(++cnt[0]<=4)printf("open %d %d %.7g %.7g %.7g %.7g\n",num,chart,double(x.l)/N,double(y.l)/N,double(z.l)/N,double(ang.l)/N);
        return;
    }
    auto sub=[](I a,bool hi){Z c=(a.l+a.h)/2;return hi?I(c,a.h):I(a.l,c);};
    bool fine=depth>=2;
    for(int n=0;n<(fine?16:8);n++)dfs(sub(x,n&1),sub(y,n&2),sub(z,n&4),fine?sub(ang,n&8):ang,depth+1);
}
int main(int argc,char**argv){
   if(argc!=2)return 3;
   num=atoi(argv[1]);
   assert(0<=num&&num<144);
   nmax=1+(num/6)%3;pi=num%6;vf=(num/18)%2?-1:1;kf=(num/36)%2?-1:1;choose2=num/72;
   long long boxes[3];
   for(chart=0;chart<3;chart++){
       auto before=visited;
       dfs({0,chart==0?N/2:N},{chart==0?-N:0,N},{-N,N},{0,5*N/12+1},0);
       boxes[chart]=visited-before;
   }
   printf("half %d boxes %lld %lld %lld depth %d open %lld rules %lld %lld %lld %lld %lld LP %lld\n",
          num,boxes[0],boxes[1],boxes[2],deepest,cnt[0],cnt[1],cnt[2],cnt[3],cnt[4],cnt[5],checkedInfeasible);
   return cnt[0]?1:0;
}
