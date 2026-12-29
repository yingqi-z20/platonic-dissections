#include "../certificate/probe.hpp"
#include <ctime>
struct Id{
  int point[3],h;
};
struct Nxt{ int r,axis; };
constexpr int MAX_ROW=50;
struct List{
 int n=0;int a[MAX_ROW];
 void add(int j){assert(n<MAX_ROW);a[n++]=j;}
};
struct Board{
    vector<vector<Nxt>> darts;
    vector<Id> vars;
    vector<int> fixed;
    vector<List> col,row;
    vector<int> trail;
    vector<signed char> status;
    int cap=0;
    int k=0;
    Board(const Trip&t,int depth,int corner,bool anchor){
       auto valid=[&](V v){
         int x=v[0],y=v[1],z=v[2];
         if(x+abs(y)+abs(z)>0)return false;
         if(corner==1&&x+y+z>-2)return false;
         return true;
       };
       vector<V> pts;map<V,int> ids;
       for(int d=0;d<=depth;d++)for(int y=-d;y<=d;y++)for(int z=-d;z<=d;z++){
          V v={-d,y,z};
          if((d+y+z)%2==0&&valid(v)){
             ids[v]=pts.size();pts.push_back(v);
          }
       }
       auto plus=[](V a,V b,int s){for(int i=0;i<3;i++)a[i]+=s*b[i];return a;};
       k=pts.size();darts.resize(k);
       for(int p=0;p<k;p++){
          for(int i=0;i<3;i++)for(int h=0;h<48;h++){
             V q=plus(pts[p],act(inv[h],t[i]),-1);
             Id R{{-1,-1,-1},h};
             bool ok=true;
             for(int j=0;j<3;j++){
                V d=plus(q,act(inv[h],t[j]),1);
                if(!valid(d)){ok=false;break;}
                auto z=ids.find(d);
                if(z==ids.end())continue;
                int u=z->second;
                if(u<p||(anchor&&!u&&(j||G[h][0]!=1))){ok=false;break;}
                R.point[j]=u;
             }
             if(!ok)continue;
             if(!p&&anchor)fixed.push_back(vars.size());
             for(int j=0;j<3;j++)if(R.point[j]>=0)darts[R.point[j]].push_back({int(vars.size()),j});
             vars.push_back(R);
          }
       }
       col.resize(k*48);
       row.resize(vars.size());
       status.resize(vars.size(),-1);
       trail.reserve(vars.size());
    }
    bool put(int x,int v){
       if(status[x]!=-1)return status[x]==v;
       status[x]=v;trail.push_back(x);
       return true;
    }
    bool force(List&l){
       bool assigned=false;
       int n=0,last=-1;
       for(int j=0;j<l.n;j++){
          int i=l.a[j];
          if(status[i]==1){if(assigned)return false;assigned=true;}
          else if(status[i]<0){n++;last=i;}
       }
       if(assigned){
           if(n)for(int j=0;j<l.n;j++)if(status[l.a[j]]<0)put(l.a[j],0);
           return true;
       }
       if(!n)return false;
       return n>1||put(last,1);
    }
    bool go(int first){
       if(--cap<0)return true;
       for(int j=first;j<int(trail.size());j++){
           auto&l=row[trail[j]];
           for(int t=0;t<l.n;t++)if(!force(col[l.a[t]]))return false;
       }
       int count=MAX_ROW,best=-1;
       for(int j=0;j<int(col.size());j++){
         auto&l=col[j];int n=0;
         for(int t=0;t<l.n;t++){
            int s=status[l.a[t]];
            if(s==1){n=0;break;}
            n+=s<0;
         }
         if(n&&n<count){count=n;best=j;if(n==2)break;}
       }
       if(best<0)return true;
       List&l=col[best];int start=trail.size();
       for(int j=0;j<l.n;j++)if(status[l.a[j]]<0){
          put(l.a[j],1);
          if(go(start))return true;
          while(int(trail.size())>start){status[trail.back()]=-1;trail.pop_back();}
       }
       return false;
    }
    bool check(const Table&w,int budget){
       cap=budget;
       for(int i:trail)status[i]=-1;trail.clear();
       for(auto&l:row)l.n=0;
       for(int i:fixed)put(i,1);
       for(int p=0;p<k;p++){
          int nx=48*p;
          for(int j=0;j<48;j++)col[nx+j].n=0;
          for(Nxt a:darts[p]){
             for(U s=w.b[a.axis]->slot[vars[a.r].h];s;s&=s-1){
                int j=nx+top(s);
                row[a.r].add(j);col[j].add(a.r);
             }
          }
          for(int j=nx;j<nx+48;j++)if(!force(col[j]))return false;
       }
       return go(0);
    }
};
int main(int argc,char**argv){
 init();string name;int ac,n,m;
 int lo=argc>1?atoi(argv[1]):0,hi=argc>2?atoi(argv[2]):100000000;
 while(cin>>name>>ac>>n>>m){
   vector<Table> V;
   for(int i=0;i<n;i++){Seq s;for(U&x:s)cin>>x;V.emplace_back(s);}
   for(int q=0;q<m;q++){
      int k;cin>>k;assert(k==1);
      T t{};Trip shape{};int M=0;
      for(int j=0;j<3;j++){
         for(int&x:shape[j])cin>>x;
         t[j][0]=shape[j];M=max(M,-shape[j][0]);
      }
      if(q<lo||q>=hi)continue;
      cerr<<q;
      Problem p(t,ac);p.build();
      vector<int> Q;
      for(int j=0;j<n;j++)if(p.quick(V[j]))Q.push_back(j);
      cerr<<" "<<Q.size();
      for(auto [d,c,cap]:vector<::V>{{1,0,25},{M,0,32},{M,1,40},{M+1,0,65},{M+2,0,150},{M+2,1,160},{M+3,0,500}}){
         if(Q.empty())break;
         if(d>12)continue; Board b(shape,d,c,ac==4&&!c);
         int u=0,r=0;
         for(int j:Q)if(b.check(V[j],cap)){
            Q[u++]=j;
            if(b.cap<0)r++;
         }
         Q.resize(u);cerr<<" "<<u<<"/"<<r;
      }
      cerr<<" t="<<double(clock())/CLOCKS_PER_SEC<<endl;
      if(!Q.empty()){
        cout<<"p"<<q<<" "<<ac<<" "<<Q.size()<<" 1\n";
        for(int j:Q){auto&s=V[j].S;cout<<s[0]<<" "<<s[1]<<" "<<s[2]<<"\n";}
        cout<<"1";for(auto v:shape)for(int x:v)cout<<" "<<x;cout<<"\n"<<flush;
      }
   }
 }
}
