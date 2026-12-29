#pragma once
#include "feasible.hpp"
constexpr Z N=1LL<<26;
struct I{
    Z l,h;
    I(int a=0):l(N*a),h(l){}
    I(Z a,Z b):l(a),h(b){assert(a<=b&&a>=-(1LL<<50)&&b<=(1LL<<50));}
    I half()const{return {(l-1)/2,(h+1)/2};}
    I abs()const{return {max({l,-h,Z(0)}),max(-l,h)};}
};
I operator+(I a,I b){return {a.l+b.l,a.h+b.h};}
I operator-(I a){return {-a.h,-a.l};}
I operator-(I a,I b){return a+(-b);}
I operator*(I a,I b){
    W p=W(a.l)*b.l,q=W(a.l)*b.h,r=W(a.h)*b.l,s=W(a.h)*b.h;
    assert(min({p,q,r,s})>=-(W(1)<<80) && max({p,q,r,s})<=(W(1)<<80));
    return {Z((min({p,q,r,s})-N+1)/N),Z((max({p,q,r,s})+N-1)/N)};
}
I reciprocal(I x){assert(x.l>N/8);return {N*N/x.h,(N*N+x.l-1)/x.l};}
I sq(I a){return a.abs()*a.abs();}
I meet(I a,I b){return {max(a.l,b.l),min(a.h,b.h)};}
I rho;
struct S {
    Z init;
    I v,d;
    S(int x=0):init(N*x),v(x),d(0){}
    S(Z a,I b,I c):init(a),v(meet(b,I(a,a)+rho*c)),d(c){}
    S half()const{assert(init%2==0);return S(init/2,v.half(),d.half());}
};
S operator+(S a,S b){return S(a.init+b.init,a.v+b.v,a.d+b.d);}
S operator-(S a){return S(-a.init,-a.v,-a.d);}
S operator-(S a,S b){return a+(-b);}
S operator*(S a,S b){
    W y=W(a.init)*b.init;assert(y%N==0);
    I d=meet(a.d*b.v+I(a.init,a.init)*b.d,a.d*I(b.init,b.init)+a.v*b.d);
    return S(Z(y/N),a.v*b.v,d);
}
S invS(S a){
    assert(a.init==N||a.init==2*N);
    Z init=N*N/a.init;I q=reciprocal(a.v);
    return S(init,q,-I(init,init)*q*a.d);
}
struct A{
    S x;I w,b,c;
    A(int y=0):x(y){}
    A(S a,I u=0,I v=0,I t=0):x(a),w(u),b(v),c(t){}
    Row row()const{
        if(x.init==0)return {x.d.h,w.h,b.h,c.h};
        I s=x.v.h>0?I(rho.l,rho.l):I(rho.h,rho.h);
        return {x.v.h,(s*w).h,(s*b).h,(s*c).h};
    }
};
A operator+(A a,A b){return {a.x+b.x,a.w+b.w,a.b+b.b,a.c+b.c};}
A operator-(A a){return {-a.x,-a.w,-a.b,-a.c};}
A operator-(A a,A b){return a+(-b);}
A operator*(S z,A a){return {z*a.x,z.v*a.w,z.v*a.b,z.v*a.c};}
using V=array<A,4>;using Rot=array<S,4>;using Perm=array<int,4>;
const Perm id={0,1,2,3},p={1,0,2,3},s={0,1,3,2},ps={1,0,3,2};
V go(const V&x,Perm g){V y;for(int i:id)y[g[i]]=x[i];return y;}
V rev(const V&x,Perm g){V y;for(int i:id)y[i]=x[g[i]];return y;}
V operator+(V x,const V&y){for(int i:id)x[i]=x[i]+y[i];return x;}
V operator-(V x,const V&y){for(int i:id)x[i]=x[i]-y[i];return x;}
V operator*(A t,const Rot&x){V y;for(int i:id)y[i]=x[i]*t;return y;}
A dot(const V&x,const Rot&y){A a=0;for(int i:id)a=a+y[i]*x[i];return a;}
