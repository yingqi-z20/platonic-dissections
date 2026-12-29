// Directional second moment with the centroid fixed on the symmetry plane.
// This code only improves the strict lower bound on 200*N. The transfers in
// Problem have already been doubled. N in this file uses the same scale.
using i64=long long;
using i128=__int128;
i64 det3(i64 z[3][3]){
   i64 c=0;
   for(int i=0;i<3;i++){
      int j=(i+1)%3,k=(i+2)%3;
      c+=z[0][i]*(z[1][j]*z[2][k]-z[1][k]*z[2][j]);
   }
   return c;
}
int tangent(i128 numerator, i128 den, int sign){
   // Round down a signed square root, or skip an excessive value in the caller.
   assert(den>0 && numerator>=0);
   int lo=0,hi=40001;
   while(hi>lo+1){
      int j=(lo+hi)/2;
      if(i128(j)*j*den<=numerator)lo=j;
      else hi=j;
   }
   if(lo>=40000)return 40001;
   return sign>=0 ? lo : -1-lo;
}
void mass(Cap&c,const Grammar&t,const Problem&b,int k){
   V f={1,(c.axis&1)?1:-1,(c.axis&2)?1:-1};
   assert(k>0&&k<=9);
   for(int i=0;i<3;i++)for(int j=0;j<k;j++)for(int a:b.t[i][j])if(abs(a)>128)return;
   for(int a=0;a<=3;a++)for(int i=-3;i<=3;i++)for(int j=-3;j<=3;j++){
      V u={a,i,j};
      if(u<=V{}||gcd(a,gcd(i,j))!=1)continue;
      i64 M[3][3]{}, D[2][2]{};
      i64 left[dim][2]{},diag[dim]{}, rhs[2]{};
      for(int r=0;r<3;r++)for(U p=t.table[r];p;p&=p-1){
         V v=act(inv[top(p)],u);
         for(int x=0;x<3;x++)for(int y=0;y<3;y++)M[x][y]+=v[x]*v[y];
         int w[2]={v[1]-f[1]*v[0],v[2]-f[2]*v[0]};
         for(int x=0;x<2;x++)for(int y=0;y<2;y++)D[x][y]+=w[x]*w[y];
         int lin[dim]{},m=0;
         for(int l=0;l<k;l++){
            lin[l]=dot(v,b.t[r][l])-dot(v,b.t[2][l]);
            m+=lin[l];
         }
         for(int l=0;l<k;l++){
            diag[l]+=i64(lin[l])*m;
            for(int x=0;x<2;x++)left[l][x]+=i64(lin[l])*w[x];
         }
         for(int x=0;x<2;x++)rhs[x]+=i64(m)*w[x];
      }
      i64 det=det3(M),d=D[0][0]*D[1][1]-D[0][1]*D[1][0];
      assert(det>=0&&d>=0);
      if(!det||!d)continue;
      i64 lo=0,hi=40000;
      while(hi>lo+1){
         i64 q=(lo+hi)/2;
         if(q*q*q<=det*1000000)lo=q;else hi=q;
      }
      assert(hi*hi*hi>det*1000000);
      i64 cf=2600*dot(u,u)-lo;
      assert(cf>0);
      i64 r0=D[1][1]*rhs[0]-D[0][1]*rhs[1];
      i64 r1=D[0][0]*rhs[1]-D[1][0]*rhs[0];
      i64 z=0,g[dim]{};
      for(int h=0;h<k;h++){
         g[h]=d*diag[h]-left[h][0]*r0-left[h][1]*r1;
         z+=g[h];
      }
      assert(z>=0);
      if(!z||z>100000000000000LL)continue;
      i128 den=i128(z)*d*cf;
      Sgn high{};
      bool ok=true;
      for(int h=0;h<k;h++){
         if(abs(g[h])>100000000000000LL){ok=false;break;}
         high[h]=tangent(i128(g[h])*g[h]*80000000,den,g[h]<0?-1:1);
         if(high[h]>40000){ok=false;break;}
      }
      if(ok&&scorev(high)>scorev(c.high))c.high=high;
   }
}
