// Four nonnegative homogeneous variables. A row is required to have nonnegative dot product.
#pragma once
#include <array>
#include <cstdio>
#include <cstdlib>
#ifdef NDEBUG
#error Assertions required
#endif
#include <cstdint>
#include <cassert>
#include <algorithm>
using namespace std;
using Z=int64_t; using W=__int128_t;
using Row=array<Z,4>; using Vec=array<W,4>;
inline long long checkedInfeasible=0;
struct Feasible{
    static constexpr int MAX=256;
    Row tab[MAX],eq[3];
    int n=0;
    static W det(const Row&a,const Row&b,const Row&c,int i,int j,int k){
        return W(a[i])*(b[j]*c[k]-b[k]*c[j])+W(a[j])*(b[k]*c[i]-b[i]*c[k])+W(a[k])*(b[i]*c[j]-b[j]*c[i]);
    }
    static W dot(const Row&a,const Vec&b){
        return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3];
    }
    bool seed(Vec&v,int k,int start=0){
        assert(0<=k&&k<=3&&0<=start&&start<=4);
        if(k==0){v={1,1,1,1};return true;}
        if(k<3){
            for(int j=start;j<=k+1;j++){
                eq[k]={};eq[k][j]=1;
                if(seed(v,k+1,j+1))return true;
            }
            return false;
        }
        int sign=0;
        for(int i=0;i<4;i++){
            W f=det(eq[0],eq[1],eq[2],(i+1)&3,(i+2)&3,(i+3)&3);
            if(i%2)f=-f;
            if(f!=0){
                int s=f<0?-1:1;
                if(sign&&s!=sign)return false;
                sign=s;
            }
            v[i]=sign*f;
        }
        return sign!=0;
    }
    // The search only proposes a short list. Recheck the empty intersection
    // by exhausting every potential vertex, independently of the search.
    int sel[4],chosen=0;
    void verify()const{
        assert(chosen>=1&&chosen<=4);
        Row r[8]={};
        for(int i=0;i<4;i++)r[i][i]=1;
        for(int i=0;i<chosen;i++){
            assert(0<=sel[i]&&sel[i]<n);
            r[i+4]=tab[sel[i]];
        }
        const int m=4+chosen;
        for(int i=0;i<m;i++)for(int j=i+1;j<m;j++)for(int k=j+1;k<m;k++){
            const auto &a=r[i],&b=r[j],&c=r[k];
            Vec v={det(a,b,c,1,2,3),-det(a,b,c,0,2,3),
                   det(a,b,c,0,1,3),-det(a,b,c,0,1,2)};
            W sum=v[0]+v[1]+v[2]+v[3];
            if(!sum)continue;
            bool cut=false;
            for(int l=0;l<m;l++){
                W d=dot(r[l],v);
                if((sum>0?d:-d)<0){cut=true;break;}
            }
            if(!cut){fprintf(stderr,"failed vertex check\n");abort();}
        }
        checkedInfeasible++;
    }
    bool solve(Vec&v,int k,int end){
        assert(0<=k&&k<=3&&0<=end&&end<=n);
        if(!seed(v,k)){chosen=k;return false;}
        for(int j=0;j<end;j++)if(dot(tab[j],v)<0){
            sel[k]=j;
            if(k==3){chosen=4;return false;}
            eq[k]=tab[j];
            if(!solve(v,k+1,j))return false;
        }
        return true;
    }
    bool ok(){Vec v;if(solve(v,0,n))return true;verify();return false;}
    void push(Row a){
        Z l=0;
        for(Z x:a)l=max(l,abs(x));
        if(l==0||*min_element(a.begin(),a.end())>=0)return;
        while(l>=(1<<29)){
            for(auto&x:a)x=(x+(x>0))/2;
            l=(l+1)/2;
        }
        assert(n<MAX);tab[n++]=a;
    }
};
