      // Verified ordering for the surviving representative 7825.
      // Supremum of the B-union in two more directions.
      assert(axis==2);
      auto V0=fg(b.d[1][0][0]);
      auto W0=fg(b.d[2][0][0]);
      assert(mn(minusv(V0[3],V0[2]))>=0 && mn(minusv(V0[2],W0[2]))>=0);
      assert(mn(minusv(W0[3],V0[3]))>=0 && mn(minusv(V0[0],W0[0]))>=0);
      Sgn gap[2]={minusv(W0[3],V0[3]),W0[2]};
      for(int j=0;j<k;j++)gap[1][j]=2*W0[2][j]-V0[2][j];
      assert(option==0||option==1);
      Sgn delta=gap[option];
      for(int i:ids){
        for(auto &row:{minusv(delta,gap[1-option]),minusv(delta,V0[0]),minusv(Sgn{},delta)}){
           if(mx(row)>0)cuts[i].push_back(vector<int>{form(row)});
        }
      }
      V last={1,-1,-1};
      for(int h=0;h<48;h++){
        V nh=act(inv[h],last);
        if(nh[0]>0)continue;
        int f=(nh[1]<0)+2*(nh[2]<0);
        for(int i=0;i<3;i++)for(int j=0;j<k;j++)
            shell[i][h][f][j]=dot(last,b.t[i][j])+V0[0][j]+delta[j];
      }
