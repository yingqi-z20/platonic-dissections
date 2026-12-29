// Finite local equations for a limiting dissection by nearly parallel copies.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <set>
#include <vector>
#include <unordered_map>
#ifdef NDEBUG
#error Assertions required
#endif
using namespace std;
using P=array<int,4>;
using G=array<int,5>;
const P id{0,1,2,3};
vector<P> perms;
P mul(P p,P q){for(int& j:q)j=p[j];return q;}
constexpr int High=255,Bad=-1,Mixed=-2;
using Row=array<P,5>;
struct Grid{
 bool symbolic;
 vector<array<array<int,24>,5>> rows;
 unordered_map<unsigned,int> keys;
 vector<int> state;
 bool le(int a,int b)const{
    if(!symbolic)return a<=b;
    for(int i:id)if(((a>>(2*i))&3)>((b>>(2*i))&3))return false;
    return true;
 }
 int diff(int a,int b)const{
    if(a==High)return High;
    if(le(b,a))return a-b;
    if(le(a,b))return Bad;
    return Mixed;
 }
 void add(P z,int unit,P w){
    Row row;
    for(int i=0;i<5;i++){
        bool bad=false,mixed=false;
        for(int j:id){
            int a=diff(z[j],i==4?w[j]:(i==j?unit:0));
            bad|=(a==Bad);
            mixed|=(a==Mixed);
            row[i][j]=a;
        }
        if(bad)row[i].fill(Bad);
        else if(mixed)return; // only signs valid throughout the family
    }
    array<array<int,24>,5> K;
    for(int i=0;i<5;i++)for(int g=0;g<24;g++){
       if(row[i][0]==Bad){K[i][g]=-1;continue;}
       unsigned v=0;
       for(int j:perms[g]){
          int t=row[i][j];assert(0<=t&&t<=255);
          v=256u*v+unsigned(t);
       }
       K[i][g]=int(keys.emplace(v,int(keys.size())).first->second);
    }
    rows.push_back(K);
 }
 // m=0 uses symbolic coefficients. Otherwise use multiples of 1/m.
 // total>0 gives the whole layer of weak compositions, not a corner.
 Grid(int mask,int m=0,int cap=0,int total=0):symbolic(m==0){
    P w={};int unit=0;
    for(int i:id)if(mask&(1<<i)){
       w[i]=symbolic?1<<(2*i):1;
       unit+=w[i];
    }
    if(!symbolic)assert(m==unit);
    if(total){
       assert(!symbolic);
       for(int a=0;a<=total;a++)for(int b=0;b<=total-a;b++)
       for(int c=0;c<=total-a-b;c++)add({a,b,c,total-a-b-c},unit,w);
    }else{
       if(symbolic)cap=2*unit;
       vector<int> pool;
       for(int a=0;a<=cap;a++)if(le(a,cap))pool.push_back(a);
       for(int h:id)for(int a:pool)for(int b:pool)if(le(b,cap-a))
       for(int c:pool)if(le(c,cap-a-b)){
          P z={};z[h]=High;
          z[(h+1)%4]=a;z[(h+2)%4]=b;z[(h+3)%4]=c;
          add(z,unit,w);
       }
    }
    state.resize(keys.size());
 }
 int test(G g){
    fill(state.begin(),state.end(),0);
    for(int d=1;d<=160;d++){
       bool changed=false;
       for(const auto& K:rows){
          int yes=0,n=0,lst[5]={};
          for(int i=0;i<5;i++){
             int j=K[i][g[i]];if(j<0)continue;
             int v=state[j];
             if(!v||abs(v)==d)lst[n++]=j;
             else if(v>0)yes++;
          }
          if(yes>1||(!yes&&!n))return d;
          if(yes||n==1)for(int i=0;i<n;i++){
             int v=yes?-d:d;
             auto &b=state[lst[i]];
             if(b==-v)return d;
             if(!b)changed=true;
             b=v;
          }
       }
       if(!changed)break;
    }
    return 0;
 }
};
int main(){
 P t=id;
 do{perms.push_back(t);}while(next_permutation(t.begin(),t.end()));
 Grid uniform(15,4,8);
 assert(uniform.rows.size()==660);
 for(int m=1;m<16;m++){
    bool single=(m&(m-1))==0;
    Grid generic(m);
    // For multiple support the next two grids are not used.
    Grid high(single?m:1,1,4),layer(single?m:1,1,0,3);
    assert(high.rows.size()==140&&layer.rows.size()==20);
    for(int a:{2,3}){
       int count=0,skips=0,easy=0,wide=0,extra=0,depth=0;
       for(int p=0;p<24;p++)if(perms[p][0]==1)
       for(int q=0;q<24;q++)if(perms[q][a==2?3:0]==2)
       for(int g=0;g<24;g++)if(perms[g][0]!=3)
       for(int f=0;f<24;f++){
          ++count;
          if((a==2&&p==7&&q==7)||(a==3&&p==8&&q==12)){
             ++skips;continue;
          }
          int r=q;
          if(a==2)r=int(find(perms.begin(),perms.end(),mul(perms[q],perms[g]))-perms.begin());
          assert(r<24);
          G poses{0,p,r,g,f};
          int d=generic.test(poses);
          if(d){depth=max(depth,d);++easy;continue;}
          if(single){
             int b=high.test(poses),c=layer.test(poses);
             if(b&&c){depth=max({depth,b,c});++wide;continue;}
          }
          if(m==15){
             int z=uniform.test(poses);
             assert(z>0);depth=max(depth,z);
          }
          printf("extra %d %d %d %d %d %d\n",m,a,p,q,g,f);
          ++extra;
       }
       assert(count==15552&&skips==432&&count==skips+easy+wide+extra);
       printf("summary %d %d %zu %d %d %d %d %d %d\n",
              m,a,generic.rows.size(),count,skips,easy,wide,extra,depth);
       fflush(stdout);
    }
 }
}
