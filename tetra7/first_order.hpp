
#pragma once
#include "arc_sign.hpp"

namespace First{
using Quad=array<int,4>;
using Row=vector<K>;
using Matrix=vector<Row>;
using Options=vector<Matrix>;

// hQ and h^2 Q accompany the identity. These four rotations are the rest.
struct Four{
    int r,q1,q2,q3,def;
};
struct Selection{
    vector<Four> v;
    int triples=0,singular=0;
    void make(const Group&G){
        ensure(G.order==3&&G.mode==2);
        v.clear();triples=singular=0;
        int n=G.n,h=G.h[1];
        for(int i=0;i<n;i++)for(int j=i;j<n;j++)for(int k=j;k<n;k++){
            int def=G.defect(Quad{0,i,j,k});
            triples++;if(!def)continue;
            singular++;
            for(int r=0;r<n;r++)if(G.rep[r]==r){
                array<int,3>t={G.mm[i][r],G.mm[j][r],G.mm[k][r]};
                int sub=G.subgroup(array<int,5>{h,r,t[0],t[1],t[2]});
                if(sub!=n&&(sub!=12||n!=24))continue;
                if(sub==12)for(int x:{h,r,t[0],t[1],t[2]})ensure(G.isA4[x]);
                sort(t.begin(),t.end());
                v.push_back({r,t[0],t[1],t[2],def});
            }
        }
    }
};

using ModRow=vector<int>;
using Mod=vector<ModRow>;
constexpr int P=1000000271,alpha=419306555,beta=P+1-alpha;
int md(I a){return int(a%P+(a%P<0?P:0));}
int mulm(int a,int b){return int(I(a)*b%P);}
int inv(int a){
    ensure(a>0&&a<P);
    int x=1,y=a;
    for(int b=P-2;b;b>>=1){
        if(b&1)x=mulm(x,y);
        y=mulm(y,y);
    }
    ensure(mulm(x,a)==1,"modular inverse");return x;
}
int residue(K x,int root){return md(md(x.a)+mulm(root,md(x.b)));}
struct ModBasis{
    Mod rows;
    vector<int> pivot;
    ModBasis(const Matrix&a,int root){
        ensure(md(mulm(root,root)-root-1)==0);
        if(a.empty())return;
        int n=a[0].size();
        for(auto&r:a){
            ensure(int(r.size())==n);
            ModRow b;for(auto x:r)b.push_back(residue(x,root));rows.push_back(std::move(b));
        }
        int rk=0,m=rows.size();
        for(int j=0;j<n&&rk<m;j++){
            int p=rk;while(p<m&&!rows[p][j])p++;
            if(p==m)continue;
            swap(rows[p],rows[rk]);int v=inv(rows[rk][j]);
            for(int l=j;l<n;l++)rows[rk][l]=mulm(v,rows[rk][l]);
            for(int i=0;i<m;i++)if(i!=rk&&rows[i][j]){
                int f=P-rows[i][j];
                for(int l=j;l<n;l++)rows[i][l]=int((rows[i][l]+I(f)*rows[rk][l])%P);
            }
            pivot.push_back(j);rk++;
        }
        rows.resize(rk);
    }
};
int lower(const Matrix&a){return int(ModBasis(a,alpha).pivot.size());}

// Rational reconstruction is only a source of candidates. All answers are
// checked on the original rows over the integers or Z[phi].
bool rational(int x,I&num,I&den){
    constexpr I bound=22360;
    I a=P,b=x,s=0,t=1;
    while(b>bound){
        I k=a/b;
        a-=k*b;swap(a,b);s-=k*t;swap(s,t);
    }
    if(abs(t)>bound||!t)return false;
    if(t<0)b=-b,t=-t;
    ensure(md(b-I(x)*t)==0);
    num=b;den=t;return true;
}
I multiply_lcm(I a,I b,I bound){
    if(!a||!b)return 0;
    I c=a/gcd(a,b);
    if(c>bound/b)return 0;
    return c*b;
}
bool lift(const ModRow&a,const ModRow&b,Row&out,I bound=1000000){
    static const int diff=inv(md(alpha-beta));
    ensure(a.size()==b.size());
    int n=a.size();out.assign(n,K(0));
    vector<K>den(n);I d=1;
    for(int i=0;i<n;i++){
        int y=mulm(md(a[i]-b[i]),diff),x=md(a[i]-mulm(alpha,y));
        if(!rational(x,out[i].a,den[i].a)||!rational(y,out[i].b,den[i].b))return false;
        d=multiply_lcm(multiply_lcm(d,den[i].a,bound),den[i].b,bound);if(!d)return false;
    }
    for(int i=0;i<n;i++){
        out[i].a*=d/den[i].a;out[i].b*=d/den[i].b;
        if(abs(out[i].a)+abs(out[i].b)>bound)return false;
    }
    return true;
}
void primitive(Row&a){
    I g=0;for(auto x:a)g=gcd(g,gcd(x.a,x.b));
    if(g>1)for(auto&x:a)x=x/g;
}
bool nonzero(const Row&a){for(auto x:a)if(!x.zero())return true;return false;}
I height(const Matrix&a){
    I h=0;for(auto&r:a)for(auto x:r)h=max(h,abs(x.a)+abs(x.b));return h;
}
struct Basis{
    Matrix rows;
    vector<int>pivot;
    I den=1;
    bool fits(const Matrix&a)const{
        if(a.empty())return true;
        int m=rows.size(),n=a[0].size();
        for(auto&r:a)for(int j=0;j<n;j++){
            K x=K(den)*r[j];
            for(int i=0;i<m;i++){
                int p=pivot[i];auto d=rows[i][p];
                ensure(d.a>0&&!d.b&&den%d.a==0);
                x=x-(K(den/d.a)*rows[i][j])*r[p];
            }
            if(!x.zero())return false;
        }
        return true;
    }
    bool build(const Matrix&a){
        ModBasis l(a,alpha),r(a,beta);
        if(l.pivot!=r.pivot)return false;
        pivot=l.pivot;rows.clear();den=1;
        for(int i=0;i<int(pivot.size());i++){
            Row x;if(!lift(l.rows[i],r.rows[i],x))return false;
            for(int j=0;j<int(pivot.size());j++){
                auto k=x[pivot[j]];
                if(j==i){ensure(k.a>0&&!k.b);den=multiply_lcm(den,k.a,1000000);if(!den)return false;}
                else ensure(k.zero());
            }
            rows.push_back(std::move(x));
        }
        ensure(height(rows)<10000,"row lift height");return fits(a);
    }
};
Matrix transpose(const Matrix&a){
    ensure(!a.empty());
    int m=a.size(),n=a[0].size();Matrix b(n,Row(m));
    for(int i=0;i<m;i++)for(int j=0;j<n;j++)b[j][i]=a[i][j];return b;
}
Matrix kernel(const Matrix&a){
    ensure(!a.empty());int n=a[0].size();
    for(auto&r:a)for(auto v:r)ensure(!v.b&&abs(v.a)<=4);
    ModBasis m(a,alpha);Matrix out;
    auto&p=m.pivot;
    for(int j=0;j<n;j++)if(!binary_search(p.begin(),p.end(),j)){
        ModRow v(n);v[j]=1;
        for(int i=0;i<int(p.size());i++)v[p[i]]=md(-m.rows[i][j]);
        Row b;ensure(lift(v,v,b,6000),"kernel lift");
        for(auto&r:a){
            K x;for(int i=0;i<n;i++)x=x+r[i]*b[i];ensure(x.zero(),"kernel test");
        }
        out.push_back(std::move(b));
    }
    ensure(lower(out)==int(out.size()));
    return out;
}

K character(const Group&G,int type,int g){
    auto perm=G.gs[g];int fix=0,sign=1;
    for(int i=0;i<5;i++){
        fix+=perm[i]==i;
        for(int j=0;j<i;j++)if(perm[j]>perm[i])sign=-sign;
    }
    if(type==0)return 1;
    if(G.n==24){
        fix--;
        if(type==1)return sign;
        if(type==2)return fix-1;
        if(type==3)return sign*(fix-1);
        int axes=0;
        for(int i=0;i<3;i++)axes+=!G.M[g][i][i].zero();
        return axes-1;
    }
    if(type==1)return fix-1;
    if(type==4)return g==0?5:fix==1?1:fix==2?-1:0;
    auto a=(G.M[g][0][0]+G.M[g][1][1]+G.M[g][2][2])/2;
    if(type==3)a={a.a+a.b,-a.b};
    return a;
}

Matrix spanColumns(const Matrix&L,bool prove_upper){
    auto rows=ModBasis(transpose(L),alpha).pivot;
    Matrix B;for(int i:rows)B.push_back(L[i]);
    int r=B.size(),d=L[0].size();ensure(r>0&&r<=d);
    if(!prove_upper||r==d)return B;
    ensure(r<=4);
    auto cols=ModBasis(B,alpha).pivot;ensure(int(cols.size())==r);
    for(int j=0;j<d;j++)if(!binary_search(cols.begin(),cols.end(),j)){
        auto c=cols;c.push_back(j);
        array<W,5> co;
        for(int k=0;k<=r;k++){
            array<int,4> pos{};
            int cnt=0;for(int i=0;i<=r;i++)if(i!=k)pos[cnt++]=i;
            do{
                int sign=k;W m;m.set(1);
                for(int i=0;i<r;i++){
                    for(int z=0;z<i;z++)sign+=pos[z]>pos[i];
                    W n;n.product(m,B[i][c[pos[i]]]);m=n;
                }
                co[k].plus(m,sign%2?-1:1);
            }while(next_permutation(pos.begin(),pos.begin()+r));
        }
        ensure(!co[r].zero());
        for(auto&v:L){
            W q;for(int k=0;k<=r;k++)q.product(co[k],v[c[k]]);
            ensure(q.zero(),"left rank");
        }
    }
    return B;
}


struct Block{Matrix Z,F;};
struct Packet{
    int n=0,m=0,d=0;
    int ls[60]{},inc[60][60]{};
    Matrix A,X,Y,Z,shift;
    Quad v;
    Group&G;
    Packet(Group&grp,Quad quad):v(quad),G(grp){
        bool seen[60]={true};ls[n++]=0;
        for(int j=0;j<n;j++)for(int p:{G.h[1],v[1],v[2],v[3]}){
            int g=G.mm[p][ls[j]];if(!seen[g])ls[n++]=g,seen[g]=true;
        }
        for(int j=0;j<n;j++){
            int g=ls[j];
            if(G.rep[g]!=g)inc[g][m]=1,inc[G.rep[g]][m]=-1,m++;
        }
        A.assign(m,Row(n));
        for(int j=0;j<n;j++)for(int p:v)for(int i=0;i<m;i++)A[i][j]=A[i][j]+K(inc[G.mm[p][ls[j]]][i]);
        X=kernel(transpose(A));Y=kernel(A);d=X.size();
        ensure(d&&n-int(Y.size())==m-d);
        Z.assign(60,Row(d));
        for(int i=0;i<n;i++){
            int g=ls[i];
            for(int j=0;j<d;j++)for(int k=0;k<m;k++)Z[g][j]=Z[g][j]+K(inc[g][k])*X[j][k];
        }
        shift.assign(n,Row(3));
        for(int j=0;j<n;j++)for(int i=0;i<3;i++){
            auto&M=G.M[ls[j]];shift[j][i]=M[i][0]+K(3)*M[i][1]+K(7)*M[i][2];
        }
    }
    Matrix project(int type)const{
        Matrix y(Y.size(),Row(n));
        for(int i=0;i<n;i++)for(int j=0;j<n;j++){
            K c=character(G,type,G.mm[G.iv[ls[i]]][ls[j]]);if(c.zero())continue;
            for(int k=0;k<int(Y.size());k++)y[k][i]=y[k][i]+c*Y[k][j];
        }
        Matrix out;
        for(auto&r:y)if(nonzero(r)){
            primitive(r);
            for(auto&l:A){
                K s;for(int i=0;i<n;i++)s=s+r[i]*l[i];ensure(s.zero(),"column kernel");
            }
            out.push_back(std::move(r));
        }
        return out;
    }
    Matrix derivative(const Matrix&y)const{
        Matrix c(y.size(),Row(9*d));
        for(int i=0;i<n;i++)for(int s=1;s<4;s++){
            int g=G.mm[v[s]][ls[i]];
            for(int r=0;r<d;r++)if(!Z[g][r].zero())for(int j=0;j<3;j++){
                K z=Z[g][r]*shift[i][j];if(z.zero())continue;
                for(int k=0;k<int(y.size());k++){
                    auto&u=c[k][9*r+3*(s-1)+j];u=u+z*y[k][i];
                }
            }
        }
        for(auto&r:c)primitive(r);
        return c;
    }
    vector<Block> blocks()const{
        vector<Block> out;
        for(int t=0;t<5;t++){
            auto y=project(t);if(y.empty())continue;
            auto C=derivative(y);
            ensure(height(C)<1000000&&height(y)<30000);int dim=lower(C);if(!dim)continue;
            Matrix L,R;
            for(auto&w:C){
                for(int i=0;i<d;i++){
                    Row v(9);copy_n(w.begin()+9*i,9,v.begin());
                    if(nonzero(v))R.push_back(std::move(v));
                }
                for(int j=0;j<9;j++){
                    Row v(d);for(int i=0;i<d;i++)v[i]=w[9*i+j];
                    if(nonzero(v))L.push_back(std::move(v));
                }
            }
            if(dim!=lower(L)*lower(R))continue;
            Basis F;
            ensure(F.build(R),"right rank");
            auto Z=spanColumns(L,F.rows.size()>1);
            ensure(int(Z.size()*F.rows.size())==dim);
            out.push_back({Z,F.rows});
        }
        return out;
    }
    Options options()const{
        auto b=blocks();
        vector<Basis>opts;
        for(int bits=0;bits<(1<<b.size());bits++){
            Matrix L,R;
            for(int i=0;i<int(b.size());i++){
                if(bits>>i&1)L.insert(L.end(),b[i].Z.begin(),b[i].Z.end());
                else R.insert(R.end(),b[i].F.begin(),b[i].F.end());
            }
            if(lower(L)==d)continue;
            Basis a;ensure(a.build(R),"combined lift");
            bool found=false;
            for(auto&x:opts)if(a.fits(x.rows)){found=true;break;}
            if(found)continue;
            opts.erase(remove_if(opts.begin(),opts.end(),[&](auto&x){return x.fits(a.rows);}),opts.end());
            opts.push_back(std::move(a));
        }
        Options out;
        for(auto&q:opts)out.push_back(std::move(q.rows));
        return out;
    }
};

struct Normal{
    Quad v{},pos{};
    int k=-1;
    Normal(const Group&G,const Quad&p){
        for(int u=0;u<G.n;u++)if(G.inside(G.mm[u][G.mm[G.h[1]][G.iv[u]]])){
            for(int a:p){
                array<pair<int,int>,4> w;
                for(int i=0;i<4;i++)w[i]={G.mm[u][G.mm[G.mm[p[i]][G.iv[a]]][G.iv[u]]],i+1};
                sort(w.begin(),w.end());Quad t;
                for(int i=0;i<4;i++)t[i]=w[i].first;
                if(k<0||t<v){v=t;k=u;for(int i=0;i<4;i++)pos[i]=w[i].second;}
            }
        }
        ensure(k>=0&&v[0]==0);
    }
};
}

