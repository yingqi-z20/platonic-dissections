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
