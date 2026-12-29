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
