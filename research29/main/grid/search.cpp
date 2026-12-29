// C++17. Exact paired interval coverings. No SAT or floating point.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>

using std::uint64_t;
using std::cout;
#ifndef BITS
#define BITS 512
#endif
constexpr int words = (BITS + 63) / 64;
struct Mask {
    std::array<uint64_t, words> a{};
    Mask shift(int d) const {
        Mask m;
        const int q=d/64, b=d%64;
        for (int j=q; j<words; ++j) {
            m.a[j]=a[j-q]<<b;
            if (b && j>q) m.a[j]|=a[j-q-1]>>(64-b);
        }
        return m;
    }
    int first() const {
        for (int j=0; j<words; ++j)
            if (a[j]) return 64*j+__builtin_ctzll(a[j]);
        return BITS;
    }
    bool test(int j) const {return (a[j/64]>>(j%64))&1;}
    Mask add(int j) const {
        Mask m=*this;
        m.a[j/64]|=uint64_t(1)<<(j%64);
        return m;
    }
    Mask operator^(Mask b) const {
        for(int j=0;j<words;++j)b.a[j]^=a[j];
        return b;
    }
    bool contains(Mask b) const {
        uint64_t u=0;
        for(int j=0;j<words;++j)u|=(~a[j])&b.a[j];
        return !u;
    }
    bool disjoint(Mask b) const {
        uint64_t u=0;
        for(int j=0;j<words;++j)u|=a[j]&b.a[j];
        return !u;
    }
};
int r,k,L,h,m;
uint64_t leaves,nodes;
void print_set(Mask a,int width) {
    bool comma=false;
    for(int i=0;i<=width;++i)if(a.test(i)){
        if(comma)cout<<',';
        cout<<i;
        comma=true;
    }
    cout<<' ';
}

// x,y are the unfilled positions of the two lines.  A and B are the
// reflections of a and b in [0,m], and v is the reflection of u in [0,h].
// a contains 0 and B contains 0. For a smaller gap on the second line,
// exchange the two lines AND replace all three sets by their reflections.
void visit(Mask x, Mask y, Mask a, Mask b, Mask A, Mask B, Mask u, Mask v,
           int p, int q, int f, bool flipped) {
    ++nodes;
    int i=x.first(),j=y.first();
    if (i==BITS && j==BITS) {
        assert(!p && !q && !f);
        ++leaves;
        print_set(flipped?v:u,h);
        print_set(flipped?B:a,m);
        print_set(flipped?A:b,m);
        cout<<'\n';
        return;
    }
    if(i>j) {
        std::swap(x,y); std::swap(i,j);
        std::swap(a,B); std::swap(A,b); std::swap(u,v);
        std::swap(p,q); flipped=!flipped;
    }
    // Possibility 1. Put i into u. Its contributions use all existing offsets.
    if (f && i<h) {
        Mask t=a.shift(i), T=A.shift(h-i);
        Mask s=b.shift(i), S=B.shift(h-i);
        if(t.disjoint(T) && s.disjoint(S) && x.contains(t^T) && y.contains(s^S))
            visit(x^t^T,y^s^S,a,b,A,B,u.add(i),v.add(h-i),p,q,f-1,flipped);
    }
    // Possibilities 2,3. Put i or m-i into a.
    if (p && i<=m) {
        if (!b.test(i)) {
            Mask t=u.shift(i), T=v.shift(m-i);
            if(t.disjoint(T) && x.contains(t^T))
                visit(x^t^T,y,a.add(i),b,A.add(m-i),B,u,v,p-1,q,f,flipped);
        }
        if (2*i!=m && !B.test(i)) {
            Mask t=v.shift(i), T=u.shift(m-i);
            if(t.disjoint(T) && x.contains(t^T))
                visit(x^t^T,y,a.add(m-i),b,A.add(i),B,u,v,p-1,q,f,flipped);
        }
    }
}
int main(int argc,char**argv) {
    if(argc!=3)return 2;
    r=std::atoi(argv[1]); k=std::atoi(argv[2]); L=2*r*k;
    if (r<1||k<1||L>BITS)return 2;
    Mask all,one=Mask{}.add(0);
    for(int i=0;i<L;++i)all=all.add(i);
    for(h=k-1;h<=L-2;++h) {
        if(k==1&&h)break;
        m=L-1-h;
        if(m+1<2*r)continue;
        Mask u=one.add(h);
        if(!u.disjoint(u.shift(m)))continue;
        Mask x=all^u^u.shift(m);
        visit(x,x,one,one.shift(m),one.shift(m),one,u,u,
              r-1,r-1,k-(h?2:1),false);
    }
    std::cerr<<r<<' '<<k<<' '<<leaves<<' '<<nodes<<'\n';
}
