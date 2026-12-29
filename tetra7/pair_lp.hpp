#pragma once
#ifndef T7D
#define T7D 9
#endif
#include "arc_lp.hpp"
static_assert(numeric_limits<double>::radix==2 && numeric_limits<double>::digits>=53);
static_assert(D==9||D==13);
constexpr int startBox=(D==9?7:13);

struct Bound{
    static constexpr I denom=I(1)<<27;
    struct Rng{
        I lo,hi;
        Rng operator*(I x)const{return x>=0?Rng{x*lo,x*hi}:Rng{x*hi,x*lo};}
        Rng operator+(Rng v)const{return {lo+v.lo,hi+v.hi};}
        Rng div(I q)const{
            ensure(q>0);
            return {lo/q-I(lo%q<0),hi/q+I(hi%q>0)};
        }
        Rng mul(Rng t)const{
            Rng x=*this*t.lo,y=*this*t.hi;
            return Rng{min(x.lo,y.lo),max(x.hi,y.hi)}.div(denom);
        }
    };
    Rng val[5][5][2];
    const Arc arc;
    Bound(Arc a):arc(a){
        I d=denom;
        I k=I(floor((sqrt2_mode?sqrt(2.):.5*(sqrt(5.)+1))*d));
        auto square=[=](I x){return sqrt2_mode?x*x-2*d*d:x*x-x*d-d*d;};
        ensure(k>d&&k<2*d&&square(k)<0&&square(k+1)>0);
        Rng c={k,k+1};
        for(int i=0;i<5;i++){
            Rng w[5]={{d,d}};
            for(int j=1;j<=4;j++) {
                I t=arc.a+I(j<=i);
                for(int n=j;n>0;n--)w[n]=(w[n]*(j-n)+((w[n-1]*t)*n).div(arc.den())).div(j);
            }
            for(int j=0;j<5;j++){
                val[i][j][0]=w[j];val[i][j][1]=w[j].mul(c);
                ensure(abs(w[j].lo)<=d&&abs(w[j].hi)<=d);
            }
        }
    }
    I upper(const Poly&p,int i)const{
        I ans=0;
        for(int j=0;j<5;j++){
            K x=p.v[j];const Rng*k=val[i][j];
            if(x.a)ans+=x.a*(x.a>0?k[0].hi:k[0].lo);
            if(x.b)ans+=x.b*(x.b>0?k[1].hi:k[1].lo);
        }
        return ans;
    }
    bool negative(const Poly&p)const{
        if(p.zero())return false;
        bool ok=true;
        for(int i=0;i<5;i++)if(upper(p,i)>=0){ok=false;break;}
        if(ok)return true;
        return arc.sign(p)==-1;
    }
    bool close(const Rule*const r[],I weights[],int n){
        Form v{};
        bool strict=false;
        for(int j=0;j<n;j++)if(weights[j]){
            ensure(weights[j]>0&&weights[j]<=(1<<25));
            auto&a=r[j]->a;
            if(!a[D].zero()){
                if(!(a[D]-Poly(K(-1))).zero())return false;
                strict=true;
            }
            for(int i=0;i<D;i++)for(int k=0;k<5;k++){
                v[i].v[k].a+=a[i].v[k].a*weights[j];v[i].v[k].b+=a[i].v[k].b*weights[j];
            }
        }
        I m=0;
        for(int i=0;i<D;i++)m=max(m,v[i].norm());
        if(m>=(1<<30))return false;
        for(int i=0;i<5;i++){
            I z=upper(v[0],i);
            if(z>0||(!z&&!strict))return false;
            for(int j=1;j<D;){
                I t=0;int step=j<startBox?3:1;for(int u=j;u<j+step;u++)t=max(t,upper(v[u],i));z+=t;j+=step;
                if(z>0||(!z&&!strict))return false;
            }
        }
        return true;
    }
};
struct Times{
    long long cheap=0,miss=0,full=0,pivots=0,hard=0,tries=0,starts=0,split=0;
    void info()const{
        cerr<<"cheap "<<cheap<<" miss "<<miss<<" full "<<full<<" pivots "<<pivots<<" hard "<<hard<<" tries "<<tries<<" starts "<<starts<<" split "<<split<<endl;
    }
} times_;
struct ELP:LP{
    Bound bn;
    ELP(Arc arc,double rel=.5,double eps=1e-9):LP(arc,rel,eps),bn(arc){}
    static constexpr I denom=I(1)<<23;
    bool light=false;
    I dlo[5],dhi[5];
    // Obtain a single rational upper row valid on the entire arc.
    void relax(Rule&r){
        I norm=0;
        for(int k=0;k<D;k++)norm=max(norm,r.a[k].norm());
        I scale=denom;while(norm*scale>denom)scale>>=1;
        ensure(scale>=1);
        I table[D][5]={},coef[D]={};
        for(int k=0;k<D;k++){
            const auto&v=r.a[k];
            if(v.zero())continue;
            for(int i=0;i<5;i++){
                I num=bn.upper(v,i)*scale;
                I div=num>0?dlo[i]:dhi[i];
                table[k][i]=num/div+I(num%div>0);
                ensure(abs(table[k][i])<=denom);
            }
            coef[k]=table[k][2];
        }
        I best=-denom;
        for(int i=0;i<5;i++){
            I c=table[0][i];
            for(int j=1;j<startBox;j+=3){
                I z=0;for(int u=j;u<j+3;u++)z=max(z,table[u][i]-coef[u]);c+=z;
            }
            for(int j=startBox;j<D;j++)c+=max(I(0),table[j][i]-coef[j]);
            best=max(best,c);
        }
        coef[0]=best;
        for(int k=0;k<D;k++){
            ensure(abs(coef[k])<=denom);
            r.z[k]=double(coef[k])/double(denom);
            ensure(r.z[k]*denom==double(coef[k]));
        }
        ensure(r.a[D].zero()||(r.a[D]+Poly(K(1))).zero());
        r.z[D]=r.a[D].zero()?0:-1;
    }
    void prepare(const Poly&den){
        for(int i=0;i<5;i++){
            dlo[i]=-bn.upper(-den,i);dhi[i]=bn.upper(den,i);
            ensure(dlo[i]>0&&dlo[i]<=dhi[i]);
        }
        for(int j=D+1;j<int(initial.size());j++)relax(initial[j]);
        light=true;
    }
    // Integer Farkas check on the rational upper rows.
    bool quick2(const Basis&B,int k){
        const Rule* rr[D+1];double weight[D+1];
        int n=0;double largest=0;
        for(int j=0;j<=D;j++){
            if(!j&&k==0)continue;
            double z=j?-dot(B.x[j],rows[k]->z):1;
            if(!(z>eps))continue;
            rr[n]=rows.at(j?B.tight[j]:k);weight[n++]=z;
            largest=max(largest,z);
        }
        if(!n||!(largest>0&&isfinite(largest)))return false;
        I v[D]={};bool strict=false;
        for(int j=0;j<n;j++){
            double x=(weight[j]/largest)*double(I(1)<<32);if(!(x>=0&&x<double(I(1)<<33)))return false;
            I z=I(x+.5);ensure(z>=0&&z<=(I(1)<<32));
            if(!z)continue;
            if(rr[j]->z[D]>0)return false;
            strict|=rr[j]->z[D]<0;
            for(int i=0;i<D;i++){
                double h=rr[j]->z[i]*denom;
                ensure(abs(h)<=denom&&h==I(h));
                v[i]+=z*I(h);
            }
        }
        I z=v[0];
        for(int i=1;i<startBox;i+=3)z+=max({I(0),v[i],v[i+1],v[i+2]});for(int i=startBox;i<D;i++)z+=max(I(0),v[i]);
        return z<0||(!z&&strict);
    }

    // Integer Farkas check on the original polynomials.
    bool quick(const Basis&B,int k){
        const Rule* rr[D+1];
        double weight[D+1];I wt[D+1];
        int n=0;double largest=0,scale=0;
        for(int j=0;j<=D;j++){
            if(!j&&k==0)continue;
            double z=j?-dot(B.x[j],rows[k]->z):1;
            if(!(z>eps))continue;
            auto p=rows.at(j?B.tight[j]:k);
            I norm=0;double magn=1;
            for(auto&x:p->a)norm=max(norm,x.norm()),magn=max(magn,abs(x.value(ref)));
            rr[n]=p;
            z/=magn;
            weight[n++]=z;
            largest=max(largest,z);scale+=z*norm;
        }
        if(!n||!(largest>0&&isfinite(largest)))return false;
        double w=min((1<<24)/largest,(1<<29)/max(scale,largest));
        for(int j=0;j<n;j++){double v=w*weight[j];if(!(v>=0&&v<(1<<25)))return false;wt[j]=I(v+.5);}
        return bn.close(rr,wt,n);
    }
#if T7D == 13

    // A nonnegative, linearly varying Farkas weight on each endpoint.
    bool interpolated(const Basis&B,int k){
        const Rule*rr[D+1];rr[0]=rows.at(k);
        for(int i=1;i<=D;i++)rr[i]=rows.at(B.tight[i]);
        I weight[2][D+1]{};
        for(int side=0;side<2;side++){
            double m[D][D+1]{};
            double t=arc.point(side);
            double scale[D+1];
            for(int j=0;j<=D;j++){
                scale[j]=1;
                for(int i=0;i<D;i++){
                    auto x=rr[j]->a[i+1].value(t);scale[j]=max(scale[j],abs(x));
                    m[i][j?j-1:D]=j?x:-x;
                }
                for(int i=0;i<D;i++)m[i][j?j-1:D]/=scale[j];
            }
            for(int j=0;j<D;j++){
                int p=j;for(int i=j+1;i<D;i++)if(abs(m[i][j])>abs(m[p][j]))p=i;
                if(abs(m[p][j])<1e-13)return false;
                if(p!=j)swap(m[p],m[j]);
                double x=1./m[j][j];
                for(int i=j;i<=D;i++)m[j][i]*=x;
                for(int i=0;i<D;i++)if(i!=j){
                    auto a=m[i][j];
                    for(int h=j;h<=D;h++)m[i][h]-=a*m[j][h];
                }
            }
            double maxw=0,sz=0,val[D+1]{};
            for(int j=(k==0);j<=D;j++){
                auto v=(j?m[j-1][D]:1.)/scale[j];
                if(!isfinite(v))return false;
                if(v<=0)continue;
                val[j]=v;maxw=max(maxw,v);
                I norm=0;
                for(int h=0;h<D;h++)norm=max(norm,rr[j]->a[h].norm());
                sz+=v*norm;
            }
            if(!(maxw>0&&isfinite(sz)))return false;
            double z=min((1<<24)/maxw,(1<<26)/max(maxw,sz));
            for(int j=0;j<=D;j++){
                double q=z*val[j];if(!(q>=0&&q<(1<<25)))return false;
                weight[side][j]=I(q+.5);
            }
        }
        Form f[2]{};
        bool strict=true;
        for(int s=0;s<2;s++){
            bool yes=false;
            for(int j=0;j<=D;j++)if(weight[s][j]){
                I w=weight[s][j];ensure(w>0&&w<=(1<<25));
                auto&a=rr[j]->a;
                if(!a[D].zero()){
                    if(!(a[D]-Poly(K(-1))).zero())return false;
                    yes=true;
                }
                for(int i=0;i<D;i++)f[s][i]=f[s][i]+a[i]*K(w);
            }
            for(int i=0;i<D;i++)if(f[s][i].norm()>=(1<<27))return false;
            strict&=yes;
        }
        for(int i=0;i<=5;i++){
            auto upper=[&](int l){
                return (i<5?(5-i)*bn.upper(f[0][l],i):0)
                      +(i>0?i*bn.upper(f[1][l],i-1):0);
            };
            I z=upper(0);if(z>0||(!z&&!strict))return false;
            for(int j=1;j<D;){
                I t=0;int step=j<startBox?3:1;
                for(int u=j;u<j+step;u++)t=max(t,upper(u));
                z+=t;j+=step;
                if(z>0||(!z&&!strict))return false;
            }
        }
        return true;
    }

#endif
    bool retry(){
        if(light||arc.depth<8)return false;
        auto save=rows;
        double saved_eps=eps;
        bool yes=false;
        int count=arc.depth>=11?6:2;
        for(int i=0;i<count&&!yes;i++){
            auto begin=rows.begin()+D+1;
            if((i&1)==0)reverse(begin,rows.end());
            else if(begin!=rows.end())rotate(begin,begin+(rows.end()-begin)/3,rows.end());
            eps=i<2?1e-11:i<4?1e-8:1e-13;
            Basis c;
            if(decide(c,1,D+1)==closed)yes=true;
        }
        rows.swap(save);eps=saved_eps;
        return yes;
    }


    // A negative limit is heuristic only and never closes a proof branch.
    Result decide(Basis&B,int start=1,int hard=0){
        auto attempt=[&](int k){
            if(hard<0)return closed;
            if((light&&quick2(B,k))||quick(B,k)){times_.cheap++;return closed;}
#if T7D == 13
            if(!light&&interpolated(B,k)){times_.cheap++;return closed;}
#endif
            times_.miss++;
            int m=0;for(int j=1;j<=D;j++)if(abs(dot(B.x[j],rows[k]->z))>=eps)m++;
            if(m<=hard&&certificate(B,k,false)){times_.full++;return closed;}
            if(hard>D&&certificate(B,k,true)){times_.full++;return closed;}
            return unresolved;
        };
        for(int iter=0;iter<400;iter++){
            times_.pivots++;
            int k=0;double gap=-eps;
            for(int j=iter?1:start;j<size();j++){
                double t=dot(rows[j]->z,B.x[0]);
                if(t<gap){k=j;gap=t;}
            }
            if(!k)return B.x[0][D]<eps?attempt(0):possible;
            double best=0;int b=0;
            for(int j=1;j<=D;j++){
                double c=dot(rows[k]->z,B.x[j]);if(c<=eps)continue;
                double t=-B.x[j][D]/c;
                if(!b||t<best-eps||(abs(t-best)<=eps&&B.tight[j]<B.tight[b]))b=j,best=t;
            }
            if(!b)return attempt(k);
            B.tight[b]=k;
            B.x[b]=(1./dot(B.x[b],rows[k]->z))*B.x[b];
            for(int j=0;j<=D;j++)if(j!=b)B.x[j]=B.x[j]-dot(B.x[j],rows[k]->z)*B.x[b];
        }
        return unresolved;
    }
};

