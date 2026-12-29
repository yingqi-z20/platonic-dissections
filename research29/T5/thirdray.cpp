// A bound for the third ray in the half-turn branch. See thirdray.md.
#include "roots.hpp"
using Sector=array<I,4>;
const I limit=I(3).half();
bool intersect(I& x,I y){
    x.l=max(x.l,y.l);
    x.h=min(x.h,y.h);
    return x.h>=x.l;
}

int reject(Sector box){
    auto [A,j,u,v]=box;
    I B2=4-2*sq(j)-sq(A);
    if(B2.h<0)return 1;
    I B=rt(B2);if(B.h<N)return 1;B.l=max(B.l,N);
    I x=A.half(),y=B.half(),rem=limit-x-y;
    if(u.abs().l+v.abs().l>rem.h)return 1;
    u=meet(u,{-rem.h+v.abs().l,rem.h-v.abs().l});
    v=meet(v,{-rem.h+u.abs().l,rem.h-u.abs().l});
    I m0=x+y+u.abs()+v.abs();
    I m={max(m0.l,N),limit.h};
    I a=x-j.half()+u,c=x+j.half()-u,g=y-j.half()+v,f=y+j.half()-v;
    if(!intersect(a,{0,N})||!intersect(g,{0,N})||
       !intersect(c,{0,N})||!intersect(f,{0,limit.h}))return 1;
    I h=2*u-j,k=j-2*v;
    if(h.h<=0||(g+c).l>=limit.h||(a+f).l>=limit.h)return 1;
    I b2=sq(g)+sq(c);
    if(b2.l>=N)return 2;
    I b=rt(b2);
    b.h=min(b.h,N);
    if((B*root2).h<b.l)return 2;
    I S2=1-a*c,T2=1-a*c-g*f;
    if(S2.h<=0||T2.h<=0)return 2;
    I T=rt(T2),S=rt(S2);
    if(!intersect(T,rt(sq(h)+sq(k)+2*sq(j)).half())||
       !intersect(S,rt(sq(y)+sq(j).half()+sq(h).half().half())))return 2;
    if((a*A+S).l>2*N||(g*B+c*A-b).h<0||
       (g*B-c*h-b*S).h<0||(1+T2-b2-T).h<0||
       (x*h+y*k+sq(j)-T).h<0||h.h<T.l)return 3;
    I L2=3*sq(h)-2*sq(j);
    if(L2.h<0)return 4;
    I L=rt(L2);
    if(L.h<B.l && (2*S*(L-k)-(m-1)*(B+L)).h<0)return 5;

    if(T.l<=N/4)return 0;
    I D=upper((-j*g)*reciprocal(T),reciprocal(root3));
    I z3=lower(reciprocal(root3),(1+T2-b2-T)*reciprocal(T*(D+reciprocal(4))));
    z3=lower(z3,4*(A-1));
    I T1=lower((h-T)*reciprocal(81*reciprocal(100)),T*reciprocal(root3));
    I result=(z3+j*g+T1+c)*a-f*g;
    if(result.h<0 && (c.h<N/10|| (m-1-a*c).l>0)
       && (T.l>9*N/10 || ((m-1+sq(a))*T-a*h).l>0))return 6;
    return 0;
}
long long nodes,leaves[7];
int depth;
void split(Sector box,int level){
    ++nodes;
    depth=max(level,depth);
    int r=reject(box);
    if(r){++leaves[r];return;}
    int j=0;
    for(int i=1;i<4;i++)if(box[i].h-box[i].l>box[j].h-box[j].l)j=i;
    I x=box[j];
    if(x.h-x.l<2||level>=100||nodes>=100000000)abort();
    Z c=(x.h+x.l)/2;
    box[j].h=c;split(box,level+1);
    box[j].l=c;box[j].h=x.h;split(box,level+1);
}
int main(){
    split(Sector{I(N,2*N),I(-N,-3*N/8),I(-N,N),I(-N,N)},0);
    long long cnt=0;for(long long t:leaves)cnt+=t;
    assert(nodes==2*cnt-1);
    printf("thirdray boxes %lld depth %d open 0 rules",nodes,depth);
    for(int i=1;i<=6;i++)printf(" %lld",leaves[i]);
    puts("");
}
