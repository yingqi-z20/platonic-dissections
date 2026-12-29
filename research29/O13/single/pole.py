from pathlib import Path
from reach import D,generate
def buildpole(folder=D):
    generate(folder)
    c=(folder/'edge.hpp').read_text().replace('struct Cap {','struct Cap {\n int axis;')
    c=c.replace('const Grammar&t) {','const Grammar&t,int axis):axis(axis) {')
    c=c.replace('   set<vector<Sgn>> conditions;', '''   Sgn diff{},height{};
   auto W=fg(b.d[2][0][0])[axis],V0=fg(b.d[1][0][0])[axis];
   for(int j=0;j<k;j++){
      diff[j]=V0[j]-2*W[j];
      height[j]=max(0,100*(gaps[axis][j]+2*W[j])-1);
   }
   if(scorev(height)>scorev(high))high=height;
   set<vector<Sgn>> conditions;
   if(mx(diff)>0){
      if(mn(diff)>=0)conditions.insert(vector<Sgn>{});
      else conditions.insert(vector<Sgn>{diff});
   }''')
    assert 'height[j]' in c
    (folder/'margin.hpp').write_text(c)
    s=(folder/'reach.hpp').read_text().replace('#include "edge.hpp"',(folder/'pole.inc').read_text()+'\n#include "margin.hpp"')
    s=s.replace('      high=base;', '''      high=base;
      int axis=caps[ids[0]].axis;
      for(int j:ids)assert(caps[j].axis==axis);
      V normal={1,(axis&1)?1:-1,(axis&2)?1:-1};
      for(int h=0;h<48;h++){
         V nh=act(inv[h],normal);
         if(nh[0]>0)continue;
         int f=(nh[1]<0)+2*(nh[2]<0);
         for(int i=0;i<3;i++)for(int j=0;j<k;j++)
            shell[i][h][f][j]=dot(normal,b.t[i][j])-2*dot(normal,b.t[2][j]);
      }''')
    (folder/'pole.hpp').write_text(s)
    a=(folder/'reach.cpp').read_text().replace('reach.hpp','pole.hpp')
    a=a.replace('map<Sgn,vector<int>> groups;','map<pair<Sgn,int>,vector<int>> groups;')
    a=a.replace('caps.emplace_back(s,S.at(input[a]));','caps.emplace_back(s,S.at(input[a]),pole(S.at(input[a])));')
    a=a.replace('groups[c.high]', 'groups[{c.high,c.axis}]').replace('k,base,ids,caps','k,base.first,ids,caps')
    assert 'base.first' in a and 'pole(S.at' in a
    (folder/'pole.cpp').write_text(a)
if __name__=='__main__':buildpole()
