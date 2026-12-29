#include "range.hpp"
#include <cstdio>
#include <cstdlib>
#include <cmath>
using namespace std;
long long countRule[24],seen[3],open_count;
int maxdepth=8,maxnodes=10000000;
struct Pose:Feasible{
    A w{0,1},b{0,0,1},c{0,0,0,1},e=w+w+b+c,m=1+e;
    V tip{1+w,w,b,c};
    S r,x,u,S0;
    Rot R[4],U,a;
    A len;
    Perm P,q;
    int j;
    void add(A v){push(v.row());}
    void pos(const V&v){for(int i:id)add(v[i]);}
    V h(const V&y){V z=tip;for(int i:{1,2,3})z=z+y[i]*R[i];return z;}
    V f(const V&y){
        V z;A sum=0;
        for(int i:{1,2,3}){z[i]=::dot(y-tip,R[i]);sum=sum+z[i];}
        A t=-S(1).half().half()*sum;
        z[0]=m+t;for(int i:{1,2,3})z[i]=z[i]+t;return z;
    }
    V tau(const V&y){return y+(1-::dot(y,a))*U;}
    void base(const V&y){
        pos(y);pos(tau(y));pos(h(y));add(y[0]-m+A(S0));
    }
    void inD(const V&y){pos(f(y));pos(f(go(y,p)));}
    bool setup(int chart,I X,I Y,I z,int flip){
        rho=chart==2?I(1):X;
        I A0=chart==0?I(1):chart==1?Y:X,T=chart==1?I(1):Y;
        I aa=A0*rho;
        if(2*aa.l>N)return false;
        I d=(2+sq(z)).half().half(),g=reciprocal(1+d*sq(aa));
        I r0=2*A0*g,x0=-2*d*A0*aa*g;
        r=S(0,2*aa*g,r0);
        x=S(N,(1-d*sq(aa))*g,x0);
        u=x-r.half();S0=x+r.half();
        if((u.v-r.v*(1+z.abs()).half()).h<0||W(3)*x.v.h*x.v.h<W(2)*N*N)return false;
        I fac=reciprocal(chart==2?2+sq(T):1+2*sq(rho*T));
        I C0=chart==2?-4*fac:-4*T*T*rho*fac,F0=2*T*fac;
        U[0]=-S0;U[1]=u;
        for(int i=1;i<=3;i++){
            int h=i==1?0:i==2?1:-1;
            if(i>1)U[i]=S(0,r.v*(1+h*z).half(),r0*(1+h*z).half());
            a[i]=S0+U[i];
            I dk=i==1?-r0:-A0*(1+a[i].v).half();
            I k=(i==1?0:1)+rho*dk,v=h+z*rho*dk;
            I dK=dk+C0*k+F0*v,dV=z*dk+C0*v-2*F0*k;
            S K((i==1?0:N),(1+rho*C0)*k+rho*F0*v,dK);
            S V1(h*N,(1+rho*C0)*v-2*rho*F0*k,dV);
            if(flip<0)V1=-V1;
            R[i]={-(a[i]+K).half(),(a[i]-K).half(),(K+V1).half(),(K-V1).half()};
        }
        n=0;
        add(A(S(1).half())-e);add(m-A(S0));
        if(a[1].v.l<N/4)return true;
        len=invS(a[1]);
        for(int i:{2,3}){
            add(A(1)-a[i]*(m-len));
            pos(tip+(m-len)*R[i]);
        }
        return true;
    }
    bool different(){
        V v=go(tip,P),y=h(tip);
        int mark=n;
        add(tip[j]-w);
        inD(v);inD(go(v,q));
        if(ok())return true;
        n=mark;
        inD(go(go(y,p),q));
        for(Perm l:{id,q}){
            int prev=n;
            base(rev(go(y,l),P));
            if(ok())return true;
            n=prev;
        }
        n=mark;return false;
    }
    bool edge(){
        int mark=n;
        int l=5-j;
        Perm g=id;swap(g[0],g[l]);
        bool found=false;
        for(Perm l0:{id,p})for(Perm r0:{id,q}){
            Perm z;for(int i:id)z[i]=l0[r0[P[i]]];
            if(z==g)found=true;
        }
        assert(found&&l!=j&&l!=1);
        S d=a[1]*a[l]-1;
        // t* = (a_l-m)/d; d is positive
        A num=A(a[l])-m;
        add(num); add(num+num-d*e);
        if(ok()&&different())return true;
        n=mark;
        add(-num); add((a[l]+1)*e-1);
        if(ok()&&different())return true;
        n=mark;return false;
    }
    int run(int chart,I X,I Y,I z,int flip,int pi,int qp){
        if(!setup(chart,X,Y,z,flip))return 1;
        if(a[1].v.l<N/4)return 0;
        if(!ok())return 2;
        V d{m-len,len,0,0};
        inD(d);
        if(!ok())return 3;
        P={3,0,1,2};for(int i=0;i<pi;i++)next_permutation(P.begin()+1,P.end());
        q=qp?ps:s;
        j=P[2]==2?2:3;
        if(!edge())return 4;
        return 0;
    }
};
Pose task;
int depthseen;
void check(int chart,I X,I Y,I z,int flip,int pi,int qp,int depth){
    if(++seen[chart]>maxnodes){printf("budget\n");exit(1);}
    depthseen=max(depthseen,depth);
    if(depth>=2){
        int result=task.run(chart,X,Y,z,flip,pi,qp);
        if(result){countRule[result]++;return;}
    }
    if(depth>=maxdepth){
        if(open_count++<10)printf("open %d %d %d %d %.9g %.9g %.9g\n",chart,flip,pi,qp,double(X.l)/N,double(Y.l)/N,double(z.l)/N);
        return;
    }
    auto half=[](I a,bool hi){Z c=(a.l+a.h)/2;return hi?I(c,a.h):I(a.l,c);};
    for(int n=0;n<8;n++)check(chart,half(X,n&1),half(Y,n&2),half(z,n&4),flip,pi,qp,depth+1);
}
int main(){
    long long total=0;
    for(int num=0;num<16;num++){
        long long before=checkedInfeasible;
        fill(seen,seen+3,0);
        fill(countRule,countRule+24,0);
        depthseen=0;
        for(int i=0;i<3;i++)check(i,{0,i==1?N:N/2},{0,N},{-N,N},num/8?-1:1,num%4,(num/4)%2,0);
        printf("mirror %2d boxes %lld %lld %lld depth %d LP %lld rules",num,seen[0],seen[1],seen[2],depthseen,checkedInfeasible-before);
        for(int i=1;i<=4;i++)printf(" %lld",countRule[i]);
        puts("");
        total+=seen[0]+seen[1]+seen[2];
    }
    printf("mirror total boxes=%lld verified LP=%lld open=%lld\n",total,checkedInfeasible,open_count);
    return open_count?1:0;
}
