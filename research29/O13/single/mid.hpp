#pragma once
// Each vector is a linear form on the positive coefficients of the rays.
Sgn minusv(Sgn r, const Sgn&c) {
  for(int j=0;j<dim;j++) r[j]-=c[j];
  return r;
}
int scorev(const Sgn&x){return accumulate(x.begin(),x.end(),0);}
struct Cap {
 int axis;
 Sgn r{},minbound{},major{},high{};
 vector<vector<Sgn>> distinct;
 Cap(const Signs&s,const Grammar&t,int axis):axis(axis) {
   const Problem& b=s.b;
   int k=s.k;
   Sgn dist[144]{};
   vector<Sgn> all{Sgn{}};
   for(int i=0;i<3;i++)for(int h=0;h<48;h++){
     Sgn &z=dist[i*48+h];
     for(auto &v:s.shell[i][h])if(scorev(v)>scorev(z))z=v;
     all.push_back(z);
   }
   for(int i:{1,2}){
     auto d=fg(b.d[i][0][0]);
     sort(d.begin(),d.end(),[](auto&a,auto&b){return scorev(a)<scorev(b);});
     for(int j=0;j<3;j++)assert(mx(minusv(d[j],d[j+1]))<=0);
     if(i==1||scorev(minbound)>scorev(d[1]))minbound=d[1];
     if(scorev(major)<scorev(d[3]))major=d[3];
     all.push_back(d[1]); all.push_back(d[3]);
   }
   sort(all.begin(),all.end(),[](auto&a,auto&b){
      return scorev(a)!=scorev(b)?scorev(a)>scorev(b):a<b;
   });
   all.erase(unique(all.begin(),all.end()),all.end());
   for(const auto &v:all){
     if(mx(minusv(v,major))>0)continue;
     U may=0,other=0;
     for(int code=0;code<144;code++){
       bool allowed=true;
       for(auto &u:s.shell[code/48][code%48])if(mn(minusv(u,v))>=0)allowed=false;
       if(!allowed)continue;
       may|=t.bitno[code];
       if(code>=48||G[code][0]!=1)other|=t.bitno[code];
     }
     bool force=true;
     for(auto w:t.states)if(!(w&~may)&&(w&other)){force=false;break;}
     if(force){r=v;break;}
   }
   // 200N strictly exceeds high.
   high=s.high;for(int&x:high)x*=10;
   Sgn a{},d{};
   for(int j=0;j<k;j++){
     a[j]=100*(r[j]+major[j]); d[j]=235*r[j];
   }
   if(scorev(d)>scorev(high)) high=d;
   // equality is possible here, so use a weaker bound when needed
   for(int &x:a)if(x>0)x--;
   if(scorev(a)>scorev(high))high=a;
   // At the corner, approach each of the four edges from the inside.
   // gaps[a] is a lower bound on the supremum of N-F_a over Q.
   Sgn gaps[4]{r,r,r,r};
   vector<Sgn> candidates=all;
   for(int i=0;i<3;i++)for(int h=0;h<48;h++)for(const auto &v:s.shell[i][h])candidates.push_back(v);
   sort(candidates.begin(),candidates.end(),[](auto&a,auto&b){
      return scorev(a)!=scorev(b)?scorev(a)>scorev(b):a<b;
   });
   candidates.erase(unique(candidates.begin(),candidates.end()),candidates.end());
   for(int e=0;e<4;e++){
      bool moving[4]={};
      for(int a=0;a<4;a++)moving[a]=(a>>(e/2)&1)==(e%2);
      Sgn edge{};
      for(auto &v:candidates){
         if(mx(minusv(v,major))>0)continue;
         U may=0;
         for(int code=1;code<144;code++){
            bool usable=true;
            for(int a=0;a<4;a++){
               const Sgn &u=s.shell[code/48][code%48][a];
               if(moving[a]?mn(minusv(u,v))>=0:mx(u)>0){usable=false;break;}
            }
            if(usable)may|=t.bitno[code];
         }
         bool force=true;
         for(auto w:t.states)if(!(w&~may)){force=false;break;}
         if(force){edge=v;break;}
      }
      for(int a=0;a<4;a++)if(moving[a]&&scorev(edge)>scorev(gaps[a]))gaps[a]=edge;
   }
   for(int a=0;a<4;a++)for(int i:{1,2}){
      Sgn v=fg(b.d[i][0][0])[a];
      for(int j=0;j<k;j++)v[j]=max(0,100*(v[j]+gaps[a][j])-1);
      if(scorev(v)>scorev(high))high=v;
   }
   Sgn diff{},height{};
   auto W=fg(b.d[2][0][0])[axis],V0=fg(b.d[1][0][0])[axis];
   for(int j=0;j<k;j++){
      diff[j]=V0[j]-2*W[j];
      height[j]=max(0,100*(gaps[axis][j]+2*W[j])-1);
   }
   if(scorev(height)>scorev(high))high=height;
// The A-images must cover the face center if the other two unions
// miss both supporting planes. Use the inequalities of Q at that point.
{
  auto normal=[](int j) -> V {return {1,(j&1)?1:-1,(j&2)?1:-1};};
  auto orient=[](V u) -> V {if(u[0]<0)for(int&x:u)x=-x;return u;};
  auto idx=[](V u){return int(u[1]>0)+2*int(u[2]>0);};
  V n=orient(act(top(t.table[2]),normal(axis)));
  int m=idx(n);
  int ell=idx(orient(act(inv[top(t.table[1])],n)));
  for(int j=0;j<3;j++)for(U Z=t.table[j];Z;Z&=Z-1){
     int h=top(Z);
     assert(idx(orient(act(inv[h],n)))==(j==0?m:(j==1?ell:axis)));
  }
  auto pos=[](const Sgn&x){return mn(x)>=0&&mx(x)>0;};
  const auto v=fg(b.d[1][0][0]);
  const auto w=fg(b.d[2][0][0]);
  if(pos(v[m])&&pos(v[ell])&&pos(minusv(w[ell],v[ell]))&&pos(w[axis])){
    for(int j=0;j<4;j++)for(int l=0;l<3;l++){
      if(l==2&&j!=axis)continue;
      int d=3+dot(normal(j),n);
      assert(d>0&&600%d==0);
      Sgn bound{};
      for(int a=0;a<k;a++){
        bound[a]=600/d*(l==2?2:1)*(l==0?v[j][a]:w[j][a]);
        if(bound[a]>0)--bound[a];
      }
      if(scorev(bound)>scorev(high))high=bound;
    }
  }
}
   set<vector<Sgn>> conditions;
   if(mx(diff)>0){
      if(mn(diff)>=0)conditions.insert(vector<Sgn>{});
      else conditions.insert(vector<Sgn>{diff});
   }
   for(int i=0;i<3;i++)for(int j=i;j<3;j++)for(int h=0;h<48;h++){
      if(G[h][0]!=1||(!h&&i==j))continue;
      U a=t.bitno[48*i],c=t.bitno[48*j+h];bool co=false;
      if(a!=c)for(U m:t.states)if((m&a)&&(m&c)){co=true;break;}
      if(co)continue;
      F delta=b.d[i][i][0];
      delta=add(b.t[i],mapF(inv[h],b.t[j]),-1);
         vector<Sgn> clause;
         bool forced=false;
         for(int l=0;l<8;l++){
            Sgn z=r;
            for(int j=0;j<k;j++)for(int c=0;c<3;c++)
              z[j]-=delta[j][c]*((l>>c&1)?1:-1);
            if(mx(z)<=0){forced=true;break;}
            if(mn(z)>=0)continue;
            int g=gcdv(z);for(int &x:z)x/=g;
            clause.push_back(z);
         }
         if(forced)continue;
         sort(clause.begin(),clause.end());
         clause.erase(unique(clause.begin(),clause.end()),clause.end());
         vector<Sgn> need;
         for(auto&z:clause){
           bool sub=false;
           for(auto &u:clause)if(z!=u&&mn(minusv(z,u))>=0)sub=true;
           if(!sub)need.push_back(z);
         }
         conditions.insert(need);
      }

   distinct.assign(conditions.begin(),conditions.end());
 }
};
bool compat(Cone c,const vector<vector<Sgn>>&disj,int at=0){
 if(at==int(disj.size()))return true;
 for(auto &z:disj[at]){
   Cone q=c;
   if(q.cut(z,true)&&compat(q,disj,at+1))return true;
 }
 return false;
}
