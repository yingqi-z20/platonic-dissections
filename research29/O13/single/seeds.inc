      // Coordinates of t have been doubled.
      auto insert=[&](const F&z,int h){
          if(orbit.count(z))return;
          int u=pts.size();pts.push_back(z);level.push_back(h);
          for(int g:K)orbit.emplace(mapF(g,z),u);
      };
      int boost=max(0,d-2);
      for(int a=0;a<3;a++)for(int j=a;j<3;j++)for(int h:K){
          if(j==a && !h)continue;
          bool use=false;
          for(int id:ids){
             const auto &t=all.at(incoming.at(id));
             U l=t.bitno[48*a],r=t.bitno[48*j+h];
             bool agree=false;
             if(l!=r)for(U m:t.states)if((l&m)&&(r&m)){agree=true;break;}
             if(!agree){use=true;break;}
          }
          if(!use)continue;
          F delta=add(b.t[a],mapF(inv[h],b.t[j]),-1);
          auto L=fg(delta);
          for(int w=0;w<4;w++)for(int mask=0;mask<16;mask++){
              if(mask>>w&1)continue;
              Forms z{};
              bool ok=true;
              for(int q=0;q<4;q++)if(q!=w){
                 if(mask>>q&1){
                    if(mx(L[q])<=0)ok=false;
                    z[q]=L[q];
                 }else if(mn(L[q])>=0&&mx(L[q])>0)ok=false;
              }
              if(!ok)continue;
              F pt{};
              for(int c=0;c<k;c++){
                 z[w][c]=z[w^1][c]+z[w^2][c]-z[w^3][c];
                 pt[c]={(-z[0][c]-z[3][c])/2,(z[0][c]-z[1][c])/2,(z[0][c]-z[2][c])/2};
              }
              F y=add(pt,delta);
              if(outside(pt)||outside(y))continue;
              insert(pt,boost);insert(y,boost);insert(add(pt,b.t[a]),boost);
          }
      }
