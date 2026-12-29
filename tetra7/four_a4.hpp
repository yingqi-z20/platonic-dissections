#pragma once
#include "first_order.hpp"

namespace A4{
Group G;
using Quad=First::Quad;
using Mask=uint64_t;
inline int pop(Mask x){int n=0;while(x)n++,x&=x-1;return n;}
inline int first(Mask x){ensure(bool(x));int i=0;while(!(x&1))i++,x>>=1;return i;}
struct Matrix{
    Quad t{};
    int n=0,cols=0;
    int ls[60]{},row[60]{},cdata[80][4]{},len[80]{},g[80]{};
    Mask mask[80]{},use[60]{};
    explicit Matrix(Quad a):t(a){
        int h=G.h[1];bool seen[60]={true};ls[n++]=0;
        for(int i=0;i<n;i++)for(int p:{h,t[1],t[2],t[3]}){
            int u=G.mm[p][ls[i]];
            if(!seen[u])ls[n++]=u,seen[u]=true;
        }
        for(int i=0;i<n;i++)row[ls[i]]=i;
        for(int i=0;i<n;i++){
            int u=ls[i];g[cols]=u;len[cols]=4;
            for(int j=0;j<4;j++)cdata[cols][j]=row[G.mm[t[j]][u]];
            cols++;
        }
        for(int i=0;i<n;i++)if(ls[i]==G.rep[ls[i]]){
            len[cols]=3;
            for(int j=0;j<3;j++)cdata[cols][j]=row[G.mm[G.h[j]][ls[i]]];
            cols++;
        }
        ensure(n%3==0&&cols==n+n/3);
        ensure(n==12);
        for(int i=0;i<cols;i++)for(int k=0;k<len[i];k++){
            int r=cdata[i][k];
            mask[i]|=Mask(1)<<r;use[r]|=Mask(1)<<i;
        }
    }
    Mask closure(Mask active)const{
        for(;;){
            Mask save=active;
            for(int i=0;i<cols;i++){
                Mask a=mask[i]&~active;
                if(a&&!(a&(a-1)))active|=a;
            }
            if(active==save)return active;
        }
    }
    using Minor=array<Mask,2>;
    vector<Minor>list(int slack=0){
        ensure(n<=12);
        vector<Minor>v;
        int best=n+1;
        for(Mask a=1;a<(Mask(1)<<n);a++){
            int l=pop(a);if(l>best+slack)continue;
            Mask avail=0;
            for(int i=0;i<cols;i++)if(!(mask[i]&~a))avail|=Mask(1)<<i;
            if(pop(avail)<l||pop(closure(a))<n)continue;
            best=min(l,best);
            for(Mask b=avail;b;b=(b-1)&avail)if(pop(b)==l)v.push_back({a,b});
        }
        v.erase(remove_if(v.begin(),v.end(),[&](auto a){return pop(a[0])>best+slack;}),v.end());
        return v;
    }
    using Weight=array<int,27>;
    map<Weight,int>terms;
    void dfs(Mask rows,Mask columns,int sign,Weight&w){
        if(!rows){ensure(!columns);terms[w]+=sign;return;}
        int a=0,b=100;
        Mask small=0;
        for(Mask x=rows;x;x&=x-1){
            int i=first(x);Mask y=use[i]&columns;
            if(!y)return;
            if(pop(y)<b)b=pop(y),a=i,small=y;
        }
        for(Mask x=small;x;x&=x-1){
            int j=first(x),parity=pop(rows&((Mask(1)<<a)-1))+pop(columns&((Mask(1)<<j)-1));
            for(int k=0;k<len[j];k++)if(cdata[j][k]==a){
                auto change=[&](int s){
                    if(j>=n||k==0)return;
                    auto&m=G.M[G.iv[g[j]]];
                    for(int l=0;l<3;l++)for(int u=0;u<3;u++){
                        auto&v=m[l][u];ensure(!v.b&&v.a%2==0);
                        w[9*(k-1)+3*l+u]+=s*int(v.a/2);
                    }
                };
                change(1);
                dfs(rows^(Mask(1)<<a),columns^(Mask(1)<<j),sign*((parity&1)?-1:1),w);
                change(-1);
            }
        }
    }
    int expand(Minor m){
        terms.clear();Weight w{};
        dfs(m[0],m[1],1,w);
        int sum=0;
        for(auto it=terms.begin();it!=terms.end();)if(!it->second)it=terms.erase(it);else sum+=it->second,it++;
        ensure(sum==0);return int(terms.size());
    }
};

using Weight=Matrix::Weight;
using Row9=array<int,9>;
using Large=array<I,27>;
struct Space9{
    I w[512]{};
    int rank=0,piv=0;
    Row9 mat[9]{};
    Space9(){w[0]=1;}
    I minor(int m,const Row9&r)const{
        I u=0;
        for(int z=m,s=1;z;z&=z-1,s=-s){
            int i=first(z);
            u+=s*r[i]*w[m^(1<<i)];
        }
        return u;
    }
    bool zero(const Row9&r)const{
        for(int j=0;j<9;j++)if(!(piv>>j&1)&&minor(piv|(1<<j),r))return false;
        return true;
    }
    bool contained(const Space9&q)const{
        if(rank<q.rank)return false;
        for(int i=0;i<q.rank;i++)if(!zero(q.mat[i]))return false;
        return true;
    }
    void add(Row9 r){
        int d=0;for(int x:r)d=gcd(d,x);
        if(!d)return;
        for(auto&x:r){x/=d;ensure(abs(x)<=24);}
        if(zero(r))return;
        ensure(rank<8);mat[rank++]=r;piv=0;
        for(int i=0;i<512;i++)if(pop(i)==rank){
            w[i]=minor(i,r);if(w[i])piv=i;
        }
        ensure(piv);
    }
    static Row9 row(const Weight&e,int i){
        Row9 a;
        for(int l=0;l<3;l++)for(int j=0;j<3;j++)a[3*l+j]=e[9*l+3*i+j];
        return a;
    }
    Large proj(const Weight&e)const{
        Large p{};
        int k=0;
        for(int i=0;i<3;i++){
            Row9 a=row(e,i);
            for(int j=0;j<9;j++)if(!(piv>>j&1))p[k++]=minor(piv|(1<<j),a);
        }
        return p;
    }
    void match(const Weight&a,const Weight&b){
        for(int i=0;i<3;i++){
            auto r=row(a,i),s=row(b,i);
            for(int l=0;l<9;l++)r[l]-=s[l];
            add(r);
        }
    }
};
using Terms=vector<pair<Weight,int>>;
struct Solution{
    vector<Terms> polys;
    vector<Space9> out;
    int nodes=0;
    struct Class{const Weight*v=nullptr;int k=0;};
    using Pair=pair<const Weight*,const Weight*>;
    vector<Pair> residual(const Space9&sp,const Terms&t)const{
        map<Large,Class> z;
        for(auto&[v,i]:t){
            auto&c=z[sp.proj(v)];c.v=&v;c.k+=i;
        }
        vector<Class>p,m;
        int a=0,b=0;
        for(auto&[v,c]:z)if(c.k){
            (c.k>0?p:m).push_back(c);if(c.k>0)a+=c.k;else b-=c.k;
        }
        ensure(a==b);
        if(p.size()<m.size())p.swap(m);
        vector<Pair>r;
        if(m.size())for(auto x:m)r.emplace_back(p[0].v,x.v);
        return r;
    }
    void insert(vector<Space9>&a,const Space9&sp){
        for(auto&x:a)if(sp.contained(x))return;
        a.erase(remove_if(a.begin(),a.end(),[&](auto&x){return x.contained(sp);}),a.end());
        a.push_back(sp);
    }
    void solve(const Space9&sp){
        nodes++;
        ensure(nodes<1000000);
        for(auto&x:out)if(sp.contained(x))return;
        if(sp.rank==8){insert(out,sp);return;}
        for(auto&t:polys){
            auto pairs=residual(sp,t);
            if(!pairs.size())continue;
            vector<Space9>next;
            for(auto [a,b]:pairs){
                Space9 s=sp;s.match(*a,*b);ensure(s.rank>sp.rank);
                insert(next,s);
            }
            sort(next.begin(),next.end(),[](auto&a,auto&b){return (a.rank) < (b.rank);});
            for(auto&s:next)solve(s);
            return;
        }
        insert(out,sp);
    }
};
using Row3=array<int,3>;
vector<Row3> kernel(vector<Row3> a){
    auto cross=[](Row3 x,Row3 y){return Row3{x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]};};
    Row3 z{};
    for(auto p:a)if(p!=z){
        for(auto q:a)if(cross(p,q)!=z){
            auto x=cross(p,q);
            for(auto r:a)if(inner_product(x.begin(),x.end(),r.begin(),0))return {};
            return {x};
        }
        vector<Row3>v;for(int i=0;i<3;i++){Row3 e{};e[i]=1;v.push_back(cross(p,e));}return v;
    }
    return {{1,0,0},{0,1,0},{0,0,1}};
}
Space9 linear(Quad v,int def){
    Space9 sp;
    int m[3][3]{},r[4][3][3]{};
    for(int s=0;s<4;s++)for(int i=0;i<3;i++)for(int j=0;j<3;j++){
        auto z=G.M[v[s]][i][j]/2;
        ensure(!z.b&&abs(z.a)<=1);
        m[i][j]+=r[s][i][j]=int(z.a);
    }
    vector<Row3> l(4),brow(3);
    for(int i=0;i<3;i++)for(int j=0;j<3;j++){
        l[i][j]=m[j][i];l[3][j]=V[3][j];
        for(int k=0;k<3;k++)brow[i][j]+=(id[i][k]-int(G.M[G.h[1]][i][k].a/2))*m[k][j];
    }
    auto L=kernel(l);
    if(def==3)ensure(L.size()==1);
    for(auto a:L){
        Row9 y{};
        for(int s=1;s<4;s++)for(int i=0;i<3;i++)for(int j=0;j<3;j++)
            y[3*s-3+j]+=a[i]*r[s][i][j];
        sp.add(y);
        if(def!=3)continue;
        for(auto b:kernel(brow)){
            Row9 z{};
            for(int s=1;s<4;s++)for(int i=0;i<3;i++)for(int k=0;k<3;k++)if(i!=k){
                int u=3-i-k;
                for(int j=0;j<3;j++)for(int l=0;l<3;l++)
                    z[3*s-3+l]+=a[i]*r[s][u][j]*b[j]*r[s][k][l];
            }
            sp.add(z);
        }
    }
    return sp;
}

constexpr Quad classes[5]={
    {0,0,7,7},{0,3,7,11},{0,3,7,12},{0,3,11,23},{0,7,16,23}
};
void verify(ostream*out=nullptr){
    G.init(24,2);
    for(int id:{2,3,5}){
        auto v=classes[id-1];
        Matrix m(v);auto list=m.list();
        Solution sol;int count=0;
        for(auto a:list){
            int k=m.expand(a);if(!k)continue;
            count+=k;sol.polys.emplace_back(m.terms.begin(),m.terms.end());
        }
        int raw=G.defect(v);ensure(raw==6||raw==12);
        auto sp=linear(v,raw/2);sol.solve(sp);
        ensure(!sol.out.empty());
        int minrank=9,maxrank=0;
        for(auto&x:sol.out){
            minrank=min(minrank,x.rank);maxrank=max(maxrank,x.rank);
            for(int s=0;s<4;s++){
                bool blocked=false;
                for(int i=0;i<4;i++)if(i!=s){
                    Row9 row{};
                    int a=G.gs[G.iv[v[s]]][3],b=G.gs[G.iv[v[i]]][3];
                    for(int k=0;k<3;k++){
                        int z=V[a][k]+V[b][k];
                        if(i)row[3*i-3+k]=z;
                        if(s)row[3*s-3+k]=-z;
                    }
                    if(x.zero(row))blocked=true;
                }
                ensure(blocked,"cap inequality");
            }
        }
        if(out)*out<<"class "<<id<<" minors "<<sol.polys.size()<<" terms "<<count
            <<" initial "<<sp.rank<<" nodes "<<sol.nodes<<" spaces "<<sol.out.size()
            <<" dimension "<<(9-maxrank)<<".."<<(9-minrank)<<endl;
    }
}
// Identify the standard A4 by a conjugation normalizing the threefold axis.
int identify(const Group&g,First::Four cfg){
    Quad p={cfg.r,cfg.q1,cfg.q2,cfg.q3};
    for(int&x:p)x=g.mm[x][g.iv[cfg.r]];
    if(g.subgroup(array<int,4>{g.h[1],p[1],p[2],p[3]})!=12)return 0;
    for(int k=0;k<g.n;k++)if(g.inside(g.mm[k][g.mm[g.h[1]][g.iv[k]]])){
        bool ok=true;Quad q{};
        for(int i=0;i<4;i++){
            int r=g.mm[k][g.mm[p[i]][g.iv[k]]];
            if(!g.isA4[r]){ok=false;break;}
            q[i]=G.lookup(g.gs[r]);
            ensure(G.M[q[i]]==g.M[r]&&G.isA4[q[i]]);
        }
        if(!ok)continue;
        auto w=First::Normal(G,q).v;
        for(int i=0;i<5;i++)if(w==classes[i])return i+1;
    }
    throw runtime_error("A4 class");
}
bool excluded(int id){return id==2||id==3||id==5;}
} // namespace A4

