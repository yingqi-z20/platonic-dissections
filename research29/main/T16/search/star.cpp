#include <array>
#include <cstdio>
#include <vector>
#include <cstdint>
#include <string>
#include <random>
#include <algorithm>
#include <iostream>
#include <fstream>
#include <ctime>
#include <chrono>
#include <numeric>
#include <cassert>
#include <tuple>
// Experimental star partition search. Positive certificates are separately verified.
// The matching is on slots (center, colour) versus leaves. Trial changes to the
// set of centers preserve the cardinality fixed in each of the four phases.
using namespace std;
using Pos=array<int,4>;
using Pair=pair<int,int>;
using Clock=chrono::steady_clock;
auto init_time=Clock::now();
double secs(){return chrono::duration<double>(Clock::now()-init_time).count();}
mt19937 rng(13);
int rd(int n){return int(uint64_t(rng())*n>>32);}
struct Pool{
 vector<int> item,idx;
 int size()const{return int(item.size());}
 bool has(int u)const{return idx[u]>=0;}
 void init(int n){idx.assign(n,-1);item.clear();}
 void add(int u){assert(!has(u));idx[u]=size();item.push_back(u);}
 void del(int u){
  assert(has(u));int v=item.back();item[idx[u]]=v;idx[v]=idx[u];
  item.pop_back();idx[u]=-1;
 }
 int pick()const{return item[rd(size())];}
 void set(int u,bool b){if(b!=has(u)){if(b)add(u);else del(u);}}
} leftBad,rightBad;
int N=0,M,mode,tc[4],S[5],lsize[4],lamb[4]={0,0,0,0};
Pos phase[4];
vector<Pos> pt;
vector<uint8_t> kind,cls,can,cen;
vector<array<int,4>> fwd;
vector<array<int,12>> backw;
vector<int> L,R,vseen,queueV,par,book,rt;
vector<pair<int,int>> changes;
uint32_t timestamp_i=0;
int C3(int a){return a*(a-1)*(a-2)/6;}
int id(int t,Pos x){
 int a=0,b=0,c=0;
 for(int i=0;i<4;++i)if(x[i]<0)return -1;
 a=x[0]/4;b=x[1]/4;c=x[2]/4;
 return S[t]+C3(a+b+c+2)+(b+c+1)*(b+c)/2+c;
}
int topo(int x){int q=0;for(int i=0;i<4;++i)if(pt[x][i]&4)q^=i;return q;}
void vertices(int n,string key){
 N=n;
 S[0]=0;
 for(int t=0;t<4;++t){
  int k=N;
  for(int i=0;i<4;++i){phase[t][i]=(key[i]-'0'+t)%4;k-=phase[t][i];}
  assert(k>=0&&k%4==0);k/=4;lsize[t]=C3(k+3);S[t+1]=S[t]+lsize[t];
  for(int j=0;j<=k;++j)for(int s=0;s<=j;++s)for(int c=0;c<=s;++c){
   Pos x{j-s,s-c,c,k-j};
   for(int i=0;i<4;++i)x[i]=4*x[i]+phase[t][i];
   assert(id(t,x)==int(pt.size()));pt.push_back(x);cls.push_back(t);
  }
 }
 M=int(pt.size());assert(M==S[4]);
 for(int t=0;t<4;++t){
  int q=-lsize[t]+3*lsize[(t+1)%4]-9*lsize[(t+2)%4]+27*lsize[(t+3)%4];
  assert(q>=0&&q%80==0);tc[t]=q/80;
 }
}
void graph(){
 can.assign(M,1);cen.assign(M,0);
 fwd.resize(3*M);backw.resize(M);
 for(auto&v:backw)v.fill(-1);
 long long edges=0;
 for(int x=0;x<M;++x){
  for(int a=0;a<3;++a){
   int u=3*x+a,c=a+1;bool usable=false;
   for(int i=0;i<4;++i){
    Pos y=pt[x];for(int&z:y)--z;
    y[i]+=8;y[i^c]-=4;
    int v=id((cls[x]+3)%4,y);
    fwd[u][i]=v;if(v<0)continue;
    assert(v<M&&pt[v]==y&&backw[v][4*a+i]<0);
    backw[v][4*a+i]=u;
    ++edges;usable=true;
   }
   can[x]&=usable;
  }
 }
 L.assign(3*M,-1);R.assign(M,-1);
 leftBad.init(3*M);rightBad.init(M);
 vseen.assign(3*M,0);book.assign(M,0);
 par.resize(3*M);rt.resize(M);
 queueV.resize(3*M+1);
 cerr<<"graph "<<N<<" "<<M<<" centers ";for(int i:tc)cerr<<i<<" ";
 cerr<<"invalid "<<count(can.begin(),can.end(),0)<<" edges "<<edges<<" "<<secs()<<endl;
}
int score(int x){
 if(!can[x])return -1000000;
 int z=rd(10000);
 int di=0,doo=0;
 for(int u:backw[x])di+=u>=0&&can[u/3];
 for(int j=0;j<3;++j)for(int v:fwd[3*x+j])doo+=v>=0;
 if(!di)return 999999;
 if(mode==1)return z;
 if(mode>=2){
  if(topo(x)==lamb[cls[x]])z+=25000;
  if(mode==2||mode>=1000)return z;
 }
 return z+400*(doo-di);
}
void setup(int m){
 mode=m;
 for(auto&q:lamb)q=rd(4);
 if(mode>=1000)for(int i=0;i<4;++i)lamb[i]=((mode-1000)>>(2*i))&3;
 for(int t=0;t<4;++t){
  vector<Pair>A;A.reserve(lsize[t]);
  for(int i=S[t];i<S[t+1];++i)A.emplace_back(-score(i),i);
  nth_element(A.begin(),A.begin()+tc[t],A.end());
  for(int j=0;j<tc[t];++j){
   int x=A[j].second;
   if(!can[x])throw runtime_error("not enough");
   cen[x]=1;
  }
 }
 for(int x=0;x<M;++x){
  if(!cen[x])rightBad.add(x);
  else for(int a=0;a<3;++a)leftBad.add(3*x+a);
 }
}
inline void link(int u,int v){
 assert(u>=0&&v>=0&&L[u]<0&&R[v]<0&&cen[u/3]&&!cen[v]);
 L[u]=v;R[v]=u;leftBad.del(u);rightBad.del(v);
}
inline void unlink_u(int u){
 int v=L[u];assert(v>=0&&R[v]==u);
 L[u]=R[v]=-1;leftBad.add(u);rightBad.add(v);
}
int stamps=0;
long long work=0;
void flip(int l,int v,bool save){
 while(true){
  int old=L[l];
  if(old>=0){if(save)changes.emplace_back(l,old);unlink_u(l);}
  if(save)changes.emplace_back(l,~v);
  link(l,v);
  if(old<0)break;
  v=old;l=par[l];
 }
}
bool augL(int root,int bound,bool save=false){
 if(L[root]>=0||!cen[root/3])return false;
 if(++stamps>2000000000){fill(vseen.begin(),vseen.end(),0);fill(book.begin(),book.end(),0);stamps=1;}
 queueV[0]=root;vseen[root]=stamps;int n=1;
 for(int k=0;k<n&&k<bound;++k){
  int l=queueV[k];int step=rd(4);++work;
  for(int j=0;j<4;++j){
   int v=fwd[l][(step+j)&3];
   if(v<0||cen[v])continue;
   int w=R[v];
   if(w<0){flip(l,v,save);return true;}
   if(vseen[w]!=stamps){vseen[w]=stamps;queueV[n++]=w;par[w]=l;}
  }
 }
 return false;
}
bool augR(int root,int bound,bool save=false){
 if(cen[root]||R[root]>=0)return false;
 if(++stamps>2000000000){fill(vseen.begin(),vseen.end(),0);fill(book.begin(),book.end(),0);stamps=1;}
 queueV[0]=root;book[root]=stamps;int n=1;
 for(int k=0;k<n&&k<bound;++k){
  int v=queueV[k];int step=rd(12);++work;
  for(int j=0;j<12;++j){
   int u=backw[v][(step+j)%12];
   if(u<0||!cen[u/3])continue;
   int w=L[u];
   if(w<0){
    while(true){
     int old=R[v];
     if(old>=0){if(save)changes.emplace_back(old,v);unlink_u(old);}
     if(save)changes.emplace_back(u,~v);
     link(u,v);
     if(old<0)break;
     u=old;v=rt[v];
    }
    return true;
   }
   if(book[w]!=stamps){book[w]=stamps;queueV[n++]=w;rt[w]=v;}
  }
 }
 return false;
}
void stats(string label){
 int dl[4]={},dr[4]={};int q=0;
 for(int x:leftBad.item)++dl[cls[x/3]];
 for(int x:rightBad.item){
  ++dr[cls[x]];
  int de=0;for(int u:backw[x])if(u>=0&&cen[u/3])++de;
  q+=de==0;
 }
 cerr<<secs()<<" "<<label<<" miss "<<leftBad.size()<<" empty "<<q<<" dist";
 for(int i=0;i<4;++i){cerr<<" "<<dl[i];assert(dl[i]==dr[(i+3)%4]);}
 cerr<<" work "<<work<<endl;
}
void improve(int bound){
 vector<int> U=leftBad.item;
 shuffle(U.begin(),U.end(),rng);
 for(int u:U)if(leftBad.has(u))augL(u,bound);
 if(bound>4){U=rightBad.item;shuffle(U.begin(),U.end(),rng);
  for(int x:U)if(rightBad.has(x))augR(x,bound);}
}
void initial(){
 stats("initial");
 for(int t:{1,4,32,128}){
  improve(t);stats("match");
 }
}
void pivot(int x,int y){
 assert(x!=y&&cls[x]==cls[y]&&can[y]&&cen[x]&&!cen[y]&&R[x]<0&&R[y]<0);
 for(int a=0;a<3;++a){
  assert(L[3*x+a]<0&&L[3*y+a]<0);
  leftBad.del(3*x+a);leftBad.add(3*y+a);
 }
 rightBad.del(y);rightBad.add(x);cen[x]=0;cen[y]=1;
}
void remove_edge(int u){
 if(L[u]>=0){changes.emplace_back(u,L[u]);unlink_u(u);}
}
bool swapcenter(int x,int y,int bound,int z,int target,int accept){
 if(x<0||y<0||x==y||cls[x]!=cls[y]||!can[y]||!cen[x]||cen[y])return false;
 changes.clear();
 int prev=leftBad.size();
 array<int,4> V={L[3*x],L[3*x+1],L[3*x+2],z};
 array<int,5> U={3*y,3*y+1,3*y+2,R[y],target};
 for(int a=0;a<3;++a)remove_edge(3*x+a);
 if(R[y]>=0)remove_edge(R[y]);
 int mark=changes.size();pivot(x,y);
 for(int j=0;j<5;++j)if(U[j]>=0)augL(U[j],bound,true);
 augR(x,bound,true);
 for(int v:V)if(v>=0)augR(v,bound,true);
 int delta=leftBad.size()-prev;
 if(delta<=accept)return true;
 for(int j=int(changes.size())-1;j>=mark;--j){
  auto [a,b]=changes[j];
  if(b<0)unlink_u(a);else link(a,b);
 }
 pivot(y,x);
 for(int j=0;j<mark;++j)link(changes[j].first,changes[j].second);
 return false;
}
int neighbor(int v){
 int n=0,r=-1;
 for(int u:backw[v]){
  if(u<0||!can[u/3]||cen[u/3])continue;
  if(!rd(++n))r=u/3;
 }
 return r;
}
int rnd(int t,bool flag){
 for(int i=0;i<48;++i){
  int x=S[t]+rd(S[t+1]-S[t]);
  if(can[x]&&cen[x]==flag)return x;
 }
 return -1;
}
int pickbad(int t,bool flag){
 for(int i=0;i<15;++i){
  int x=flag?(leftBad.pick()/3):rightBad.pick();
  if(cls[x]==t&&can[x])return x;
 }
 return rnd(t,flag);
}
void check();
int local(int x,bool flag){
 if(x<0)return -1;
 if(rd(4)==0){
  // lattice displacement 4
  int h=rd(12);for(int j=0;j<12;++j){
   int a=h/3,b=(a+1+h%3)%4;h=(h+1)%12;
   auto y=pt[x];y[a]+=4;y[b]-=4;
   int r=id(cls[x],y);
   if(r>=0&&can[r]&&bool(cen[r])==flag)return r;
  }
 }else{
  bool exact=rd(3);
  for(int t=0;t<16;++t){
   int c=rd(3);
   int r=fwd[3*x+c][rd(4)];
   if(r<0)continue;
   int p=backw[r][exact?4*c+rd(4):rd(12)];
   if(p<0)continue;
   int y=p/3;
   if(y!=x&&can[y]&&bool(cen[y])==flag)return y;
  }
 }
 return -1;
}
void trace(){
 for(int j=0;j<min(rightBad.size(),15);++j){
  int z=rightBad.item[j],u=leftBad.item[j];cerr<<"R ";
  for(int a:pt[z])cerr<<a<<",";
  cerr<<" t"<<int(cls[z])<<" c"<<int(can[z])<<" slots ";
  for(int a:backw[z])cerr<<(a<0?"-":(cen[a/3]?"C":(can[a/3]?"l":"x")));
  cerr<<" L ";
  for(int a:pt[u/3])cerr<<a<<",";
  cerr<<" t"<<int(cls[u/3])<<" c"<<int(u%3)<<" ";
  for(int a:fwd[u])cerr<<(a<0?"-":(cen[a]?"C":(can[a]?"l":"x")));
  cerr<<endl;
 }
}
void run(double limit,int b){
 if(leftBad.size()<256)improve(M);
 int best=leftBad.size(),iterations=0;
 int neutral=0,cnt=0;double last=secs();
 while(best>0&&secs()<limit){
  ++iterations;int z=rightBad.pick(),u=leftBad.pick();int x=-1,y=-1;
  if(rd(100)<55){
   x=u/3;
   if(rd(3)==0){
    int v=fwd[u][rd(4)];
    if(v>=0&&cen[v])x=v;
   }
   y=rd(6)?local(x,false):pickbad(cls[x],false);
  }else{
   y=rd(3)?neighbor(z):z;if(y<0||!can[y])continue;
   x=rd(6)?local(y,true):pickbad(cls[y],true);
  }
  int prev=leftBad.size();
  if(swapcenter(x,y,b,z,u,(prev<12&&prev<best+5&&!rd(200))?1:rd(5)?0:-1)){
   if(leftBad.size()==prev)++neutral;
   else ++cnt;
  }
  best=min(best,leftBad.size());
  if(iterations%10000==0||secs()-last>3||(leftBad.size()<15&&iterations%15000==0)){
   if(best>0)improve(best<=12||(best<=78&&iterations%50000==0)?M:best<=512?(iterations%50000?b*8:5000):b*4);
   best=min(best,leftBad.size());
   if(iterations%50000==0||secs()-last>3){
    stats(to_string(iterations)+" win="+to_string(cnt)+" draws="+to_string(neutral));
    last=secs();
   }
  }
 }
 stats(to_string(iterations)+" end");trace();
}
void dumpstate(string name){
 ofstream f(name,ios::binary);f.write((char*)&M,4);
 f.write((char*)cen.data(),M);f.write((char*)L.data(),M*3*4);
}
void loadstate(string name){
 ifstream f(name,ios::binary);if(!f)throw runtime_error("loadstate");
 int m=0;f.read((char*)&m,4);if(m!=M)throw runtime_error("input size");
 f.read((char*)cen.data(),M);
 for(int x=0;x<M;++x){
  if(!cen[x])rightBad.add(x);
  else for(int a=0;a<3;++a)leftBad.add(3*x+a);
 }
 vector<int>T(M*3);f.read((char*)T.data(),M*3*4);
 for(int u=0;u<M*3;++u)if(T[u]>=0)link(u,T[u]);
 stats("resumed");check();
}
void check(){
 for(int x=0;x<M;++x){
  if(cen[x]){
   assert(R[x]<0&&!rightBad.has(x));
   for(int a=0;a<3;++a){int u=x*3+a;
    if(L[u]<0){assert(leftBad.has(u));continue;}
    assert(R[L[u]]==u&&!leftBad.has(u)&&find(fwd[u].begin(),fwd[u].end(),L[u])!=fwd[u].end());
   }
  }else{
   assert(rightBad.has(x)==(R[x]<0));
   for(int a=0;a<3;++a)assert(!leftBad.has(x*3+a)&&L[x*3+a]<0);
  }
 }
}
void store(const string& name){
 ofstream f(name,ios::binary);
 for(int x=0;x<M;++x){
  unsigned char q=cen[x]?64:0;
  if(cen[x])for(int c=0;c<3;++c){
   int u=3*x+c;
   if(L[u]<0)q|=128;
   else q|=int(find(fwd[u].begin(),fwd[u].end(),L[u])-fwd[u].begin())<<(2*c);
  }
  f.write((char*)&q,1);
 }
}
int main(int argc,char** argv){
 if(argc<7)return 2;
 unsigned n=stoi(argv[1]);string key=argv[2];mode=stoi(argv[3]);rng.seed(stoul(argv[4]));double limit=stod(argv[5]);
 if(key.size()!=4||n>700||n<12)return 2;
 int b=argc>7?stoi(argv[7]):80;
 vertices(n,key);graph();if(argc>8)loadstate(argv[8]);else{setup(mode);initial();}
 run(limit,b);check();if(leftBad.size())dumpstate(string(argv[6])+".state");
 if(!leftBad.size())store(argv[6]);
 return !leftBad.size()?0:3;
}
