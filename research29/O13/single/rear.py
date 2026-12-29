"""Test with the radius represented by a positive slack over the active lower bound."""
from pathlib import Path
D=Path(__file__).resolve().parent


def generate(tmp=D):
    s=(D/'small.hpp').read_text().replace('Forms shell[3][48]{};','Forms shell[3][48]{},rear[3][48]{};')
    s=s.replace('high[x]=max(high[x],v[a][x]);','high[x]=max(high[x],v[a][x]);rear[i][h][a][x]=min(rear[i][h][a][x],v[a][x]);')
    s=s.replace('bool M[4]={};','bool M[4]={},R[4]={};').replace('M[a]|=u[a]==shell[i][h][a];','{M[a]|=u[a]==shell[i][h][a];R[a]|=u[a]==rear[i][h][a];}').replace('for(bool ok:M)assert(ok);','for(bool ok:M)assert(ok);for(bool ok:R)assert(ok);')
    s=s.replace('for(int j=0;j<k;j++)v[a][j]+=shell[i][h][a][j];','''Sgn w{};
        for(int j=0;j<k;j++){
          w[j]=-100*(v[a][j]+rear[i][h][a][j])-high[j];
          v[a][j]+=shell[i][h][a][j];
        }
        if(!supply(C,w))return false;''')
    s=s.replace('s[j]=-100*s[j]-high[j];','s[j]=-100*s[j]-high[j]+(j==k-1);')
    assert 'high[j]+(j==k-1)' in s
    s=s.replace('Small<4>','Small<8>')
    (tmp/'wideback.hpp').write_text(s)
    h=(D/'compact.hpp').read_text().replace('small.hpp','wideback.hpp')
    h=h.replace('      high=base;', '''      high=base;
      assert(k<=dim&&high[k-1]==0);
      high[k-1]=100;''').replace('         if(nh[0]>0)continue;','''         if(nh[0]>0){
            int f=(nh[1]>0)+2*(nh[2]>0);
            for(int i=0;i<3;i++)for(int j=0;j<k;j++)
               rear[i][h][f][j]=-dot(normal,b.t[i][j])+2*dot(normal,b.t[2][j]);
            continue;
         }''')
    h=h.replace('for(int j=0;j<int(forms.size());j++){\n            if(j==f)', 'for(int j=0;j<int(forms.size())&&int(forms.size())<=5100;j++){\n            if(j==f)')
    (tmp/'rear.hpp').write_text(h)
    v=(D/'compact.cpp').read_text().replace('compact.hpp','rear.hpp')
    v=v.replace('k,base.first,ids,caps','k+1,base.first,ids,caps').replace('assert(k<=dim)','assert(k<dim)')
    (tmp/'rear.cpp').write_text(v)
if __name__=='__main__':
    generate()
