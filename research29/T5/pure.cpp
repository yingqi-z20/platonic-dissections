// Pure translation test on low-coordinate cells, rigid pullbacks.
#include <array>
#include <algorithm>
#include <cstdio>
#include <vector>
#include <cassert>
#include <cstdlib>
#ifdef NDEBUG
#error Assertions required
#endif
using namespace std;
using A=array<int,4>;using Row=array<int,5>;using G=array<A,5>;
const A id{0,1,2,3},p{1,0,2,3},s{0,1,3,2},ps{1,0,3,2};
A mul(A a,A b){for(int&z:b)z=a[z];return b;}
struct Grid{
 int M,K;
 vector<A> nodes;
 vector<Row> rows;
 vector<int> truth;
 int idx(const A&z)const{
    int s=0,j=-1;
    for(int i:id)if(z[i]>=0){assert(z[i]<K);s=K*s+z[i];}
        else {assert(j<0&&z[i]==-1);j=i;}
    assert(j!=-1&&j<4);
    return s*4+j;
 }
 Grid(int m,int k):M(m),K(k),truth(K*K*K*4,0){
   for(int i:id){
    A a{};a[i]=-1;
    for(int x=0;x<K;x++)for(int y=0;y<K-x;y++)for(int z=0;z<K-x-y-1;z++){
      a[(i+1)%4]=x;a[(i+2)%4]=y;a[(i+3)%4]=z;
      nodes.push_back(a);
    }
   }
 }
 int test(const G&g,int h){
   rows.clear();A w{h,h,M/2-h,M/2-h};
   for(A a:nodes){
    Row b;
    for(int q=0;q<=4;q++){
      A z;bool ok=true;
      for(int i:id){
       int j=g[q][i];
       if(a[j]<0)z[i]=-1;
       else{
        z[i]=a[j]-(q==4?w[j]:(j==q)*M);
        if(z[i]<0){ok=false;break;}
       }
      }
      b[q]=ok?idx(z):-1;
    }
    rows.push_back(b);
   }
   fill(truth.begin(),truth.end(),0);
   int cnt=1;
   // Entries assigned in the present round cannot be used as premises.
   for(int d=1;d<=3&&cnt;d++){
     cnt=0;
     for(const Row&b:rows){
       int yes=0,unk=0;
       for(int t:b)if(t>=0){
          int v=truth[t];if(v==d||v==-d)v=0;
          if(!v){unk++;}else if(v>0)yes++;
       }
       if(yes>1||(!yes&&!unk))return d;
       for(int t:b)if(t>=0&&(!truth[t]||abs(truth[t])==d)){
          int z=yes?-d:unk==1?d:0;
          if(z&&truth[t]==-z)return d;
          if(z&&!truth[t]){truth[t]=z;cnt++;}
       }
     }
   }
   return -1;
 }
};

int main(int argc,char**argv){
 int M=argc>1?atoi(argv[1]):4;assert(4<=M&&M<=64&&M%2==0);
 Grid grid(M,2*M);
 int best=0,checks=0;
 for(int mode:{0,1})for(int sw:{0,1}){
    A x=id;
    do{
       if(x[sw?2:0]!=0)continue;
       A y=id;
       do{
          if(y[sw?0:2]!=3)continue;
          G g{x,mul(p,x),mul(mode?ps:s,y),y,id};
          for(int k=0;k<=M/2;k++){
             int d=grid.test(g,k);assert(d>0&&d<=3);
             checks++;best=max(best,d);
          }
       }while(next_permutation(y.begin(),y.end()));
    }while(next_permutation(x.begin(),x.end()));
 }
 assert(checks==144*(M/2+1));
 printf("M=%d rows=%zu charts=%d depth=%d\n",M,grid.nodes.size(),checks,best);
}
