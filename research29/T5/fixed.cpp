// Fixed endpoint of a mirror. Usage: see fixed.md.
#include "roots.hpp"
using Box=array<I,5>;
long long boxes=0, rules[10]={};
int depth=0;
int reject(int halfTurn,const Box &box,int &n){
    auto [f,g,c,h,j]=box;
    I b2=sq(g)+halfTurn*sq(c),b=rt(b2),D=4-sq(c)-sq(f+g);
    if(b2.l>=N||(b+f).h<N||(b2+f*g-b).h<0||D.h<0)return 1;
    I l=rt(D.half()),a=l+f;
    if(l.h<c.l||4*g.l>7*l.h||(a+c).l>=3*N/2||(2*sq(l)+sq(f)-sq(g)-2*l*g).h<0)return 1;
    I delta=2*sq(l)+sq(f)-sq(g)-2*l*g;
    // Check each sign via an upper bound valid for both signs.
    if(delta.h<(rt(3*(2*sq(l)+sq(f-g)))*c).l)return 2;
    if(b.l<=N/8||l.l<=N/2||(a-c).l<=N)return 0;
    I k=(b2+f*g).half()*reciprocal(b);
    if(k.h<N/2||k.l>N)return 2;
    k.l=max(k.l,N/2);
    I d=1-sq(k);
    if(d.l<=N/8)return 0;
    I lam=lower((a+c-1).half(),(rt(3*sq(a)+sq(g))-2).half());
    if(lam.l<=0)return 0;
    n=5;
    if(h.l>(root3.h+1)/2||j.l>(root3.h+1)/2)return 3;
    I A=h+rt((1-sq(h))*third),B=j+rt((1-sq(j))*third);
    if((A*B+(2*h-A)*(2*j-B)-2*k).l>0)return 3;
    I r2=d-sq(h)-sq(j)+2*k*h*j;
    if(r2.h<0)return 3;
    I w=halfTurn?(c*f).half()*reciprocal(b):-c.half(),L=root2*l.half();
    int best=4;
    for(int sig:{-1,1}){
        I R=sig*rt(r2),u0=((h-k*j)*w+R*L)*reciprocal(d),x=((h-k*j)*L-R*w)*reciprocal(d);
        I u=(g*u0-halfTurn*c*j)*reciprocal(b),v=(-g*j-halfTurn*c*u0)*reciprocal(b);
        if((root2*x+4*(I(3).half()-a)-(2*u+4*c).abs()).h<0)continue;
        best=5;
        for(int e:{-1,1}){
            I F=f-e*g,C=rt(3*(2*sq(l)+sq(F)));
            if(delta.h<(C*c).l)continue;
            I V=f+e*(g+2*lam*v),X=l-root2*lam*x;
            if(X.l<=0||(e*(V*l-F*X)).l<0)return 0;
            if((e*(X*(F+2*e*l)-V*(l-e*F))-C*(c+2*lam*u).abs()).h>=0)return 0;
        }
    }
    return best;
}
void split(int mode,Box b,int level){
    ++boxes;depth=max(level,depth);
    int n=3;
    int r=reject(mode,b,n);
    if(r){++rules[r];return;}
    int j=0;
    for(int i=1;i<n;i++)if(b[i].h-b[i].l>b[j].h-b[j].l)j=i;
    if(b[j].h-b[j].l<2||level>=100||boxes>50000000){
        for(auto t:b)fprintf(stderr," %lld..%lld",(long long)t.l,(long long)t.h);
        fprintf(stderr," n=%d level=%d boxes=%lld\n",n,level,boxes);
        abort();
    }
    I t=b[j];Z m=(t.l+t.h)/2;
    b[j].h=m;split(mode,b,level+1);
    b[j]={m,t.h};split(mode,b,level+1);
}
int main(){
    for(int m:{0,1}){
        depth=0;boxes=0;for(auto &r:rules)r=0;
        split(m,Box{I(0,N),I(0,N),I(0,3*N/4),I(N/2,(root3.h+1)/2),I(N/2,(root3.h+1)/2)},0);
        long long cnt=0;for(auto r:rules)cnt+=r;
        assert(boxes==2*cnt-1);
        printf("fixed %d boxes %lld depth %d open 0 rules",m,boxes,depth);
        for(int r=1;r<=5;r++)printf(" %lld",rules[r]);
        puts("");fflush(stdout);
    }
}
