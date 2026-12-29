from pathlib import Path
s=Path('cap.hpp').read_text()
start=s.index('   vector<pair<int,F>> placed;')
end=s.index('         vector<Sgn> clause;',start)
s=s[:start]+'''   set<vector<Sgn>> conditions;
   for(int i=0;i<3;i++)for(int j=i;j<3;j++)for(int h=0;h<48;h++){
      if(G[h][0]!=1||(!h&&i==j))continue;
      U a=t.bitno[48*i],c=t.bitno[48*j+h];bool co=false;
      if(a!=c)for(U m:t.states)if((m&a)&&(m&c)){co=true;break;}
      if(co)continue;
      F delta=b.d[i][i][0];
      delta=add(b.t[i],mapF(inv[h],b.t[j]),-1);
''' +s[end:]
s=s.replace('      placed.emplace_back(G[g][0],f);\n   }','')
Path('extended.hpp').write_text(s)
s=Path('cap.cpp').read_text().replace('cap.hpp','extended.hpp').replace('>scorev(q.high)','>10*scorev(q.high)')
Path('extended.cpp').write_text(s)
