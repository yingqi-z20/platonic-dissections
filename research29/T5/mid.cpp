// Cross-edge reach and the opposite midpoint. Integer interval certificate.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
using namespace std;
using Z=int64_t; using W=__int128_t;
constexpr Z N=1LL<<30;
struct I {
    Z l,h;
    I(int v=0):l(Z(v)*N),h(l){}
    I(Z a,Z b):l(a),h(b){assert(a<=b && -4096*N<=a && b<=4096*N);}
    I half()const{return {(l-1)/2,(h+1)/2};}
    I abs()const{return {max({l,-h,Z(0)}),max(-l,h)};}
};
I operator+(I a,I b){return {a.l+b.l,a.h+b.h};}
I operator-(I a){return {-a.h,-a.l};}
I operator-(I a,I b){return a+(-b);}
I operator*(I a,I b){
    W p=W(a.l)*b.l,q=W(a.l)*b.h,r=W(a.h)*b.l,s=W(a.h)*b.h;
    return {Z((min({p,q,r,s})-N+1)/N),Z((max({p,q,r,s})+N-1)/N)};
}
I reciprocal(I x){assert(x.l>=N-64);return {N*N/x.h,(N*N+x.l-1)/x.l};}
I mx(I a,I b){return {max(a.l,b.l),max(a.h,b.h)};}
I sq(I a){I b=a.abs();return b*b;}
long long seen[3],cnt[12];int deepest[3];
int test(int chart,I X,I Y,I z){
    // A=a/rho; T=t/rho for charts 0 and 1. Chart 2 uses Y=1/t.
    I rho=chart==2?I(1):X,A=chart==0?I(1):chart==1?Y:X,T=chart==1?I(1):Y;
    I a=A*rho;
    if(2*a.l>N)return 1;
    I D=(2+sq(z)).half().half();
    I g=reciprocal(1+D*sq(a));
    I r0=2*A*g,x0=-2*D*A*a*g; // r/rho, (chi-1)/rho
    I u0=x0-r0.half(),r=rho*r0,u=1+rho*u0,S=1+rho*(x0+r0.half());
    if((u-r*(1+z.abs()).half()).h<0||3*sq(S).l>4*N)return 2;
    I f=reciprocal(chart==2?2+sq(T):1+2*sq(rho*T));
    I C0=chart==2?-4*f:-4*T*T*rho*f, F0=2*T*f;
    I V0[4],K0[4],c0[4],w0,b0,d0;
    for(int i=1;i<=3;i++){
        I h=i==1?0:i==2?1:-1;
        I da=i==1?2*x0:x0+r0*(1+(h*z).half());
        I dk=i==1?-r0:-A*(2+rho*da).half();
        I k=(i==1?0:1)+rho*dk,v=h+z*rho*dk;
        K0[i]=dk+C0*k+F0*v;
        V0[i]=z*dk+C0*v-2*F0*k;
        c0[i]=(da-K0[i]).half();
        if(i==1)continue;
        w0=mx(w0,-c0[i].half());
        b0=mx(b0,-((i==2?2:0)+rho*(K0[i]+V0[i])).half().half());
        d0=mx(d0,-((i==3?2:0)+rho*(K0[i]-V0[i])).half().half());
    }
    if((1+rho*c0[1]).l>0 && c0[2].l>0 && c0[3].l>0)return 3;
    I w=rho*w0;
    if((2*w+b0+d0).l*3>N)return 4;
    if((sq(S)*(1+2*sq(1+2*w))).l>4*N)return 5;
    I db=(K0[2]+K0[3]-3*K0[1]).half();
    I v=(3*V0[1]-V0[2]-V0[3]).half(),av=v.abs();
    I cost=2*(1+rho*db)+rho*av;
    if(cost.l<0)return 0;
    I keep=v.l>=0?b0:v.h<=0?d0:I(min(b0.l,d0.l),max(b0.h,d0.h));
    I diff=av*(I(1).half()-keep)-cost*w0;
    I target=u0-db-av.half()+mx(diff,diff+diff.half());
    if(target.h<0)return 6;
    return 0;
}
void check(int chart,I x,I y,I z,int depth){
    ++seen[chart];deepest[chart]=max(deepest[chart],depth);
    int why=test(chart,x,y,z);
    if(why){cnt[why]++;return;}
    if(depth>=26){
        fprintf(stderr,"open %d [%g,%g] [%g,%g] [%g,%g]\n",chart,double(x.l)/N,double(x.h)/N,
           double(y.l)/N,double(y.h)/N,double(z.l)/N,double(z.h)/N);
        exit(1);
    }
    auto sub=[](I a,bool hi){Z c=(a.l+a.h)/2;return hi?I(c,a.h):I(a.l,c);};
    for(int n=0;n<8;n++)check(chart,sub(x,n&1),sub(y,n&2),sub(z,n&4),depth+1);
}
int main(){
    for(int i=0;i<=2;i++){
        check(i,{0,i==1?N:N/2},{0,N},{-N,N},0);
        printf("mid chart %d boxes=%lld depth=%d\n",i,seen[i],deepest[i]);
    }
    for(int i=1;i<=6;i++)printf("rule %d leaves=%lld\n",i,cnt[i]);
}
