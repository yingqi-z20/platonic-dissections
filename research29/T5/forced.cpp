// Three placements of the forced pair. See forced.md.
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

    if(32*f.h<=N)return 6;
    I al=A-1,la=h*reciprocal(T)-1;
    I R=lower(third,100*(al+la)*reciprocal(173));
    I Q=19*reciprocal(100);
    R=lower(R,third*(al+la+2*Q));
    I E=78*reciprocal(100)*sq(R);
    I D=upper(0,-j-h);
    I K=a*(1-la-E)-c,v0=g-(f+D-a*al);
    I z=upper(0,-j+f-g)-a*lower(2*R,third*(4*al+2*E));
    I z0=upper(0,-j+f-g);
    I J=upper(0,3*b-4*c);
    I H=(4*c+b)*Q+lower((4*c+b+J)*R,upper(0,4*c+b-J)*R+J*(al+Q));
    I test=(4*g-3*b)*v0-(4*c+b)*h-2*b*z0+a*H;
    if((4*g-3*b).l<0 || lower(test,(4*g-3*b)*v0-(4*c+b)*K-2*b*z).h>=0)return 0;
    if((a*(al+root3*(la+E))-2*f).h>=0)return 0;
    if((a*(2*al+E)-f-limit*D).h<0)return 7;
    if((root3*(a*A-f-D)-f-a*(1-la-E)).h<0)return 8;
    return 0;
}
long long nodes,leaves[9];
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
    printf("forced boxes %lld depth %d open 0 rules",nodes,depth);
    for(int i=1;i<=8;i++)printf(" %lld",leaves[i]);
    puts("");
}
