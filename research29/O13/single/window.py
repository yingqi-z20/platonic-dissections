from pathlib import Path
from reach import D,generate

def full(folder=D):
    generate(folder)
    a=(folder/'radius100.hpp').read_text()
    a=a.replace('Forms shell[3][48]{};', 'Forms shell[3][48]{},rear[3][48]{};')
    a=a.replace('high[x]=max(high[x],v[a][x]);','high[x]=max(high[x],v[a][x]);rear[i][h][a][x]=min(rear[i][h][a][x],v[a][x]);')
    a=a.replace('bool M[4]={};','bool M[4]={},R[4]={};').replace('M[a]|=u[a]==shell[i][h][a];','{M[a]|=u[a]==shell[i][h][a];R[a]|=u[a]==rear[i][h][a];}')
    a=a.replace('for(bool ok:M)assert(ok);','for(bool ok:M)assert(ok);for(bool ok:R)assert(ok);')
    a=a.replace('for(int j=0;j<k;j++)v[a][j]+=shell[i][h][a][j];','''Sgn w{};
        for(int j=0;j<k;j++){
          w[j]=-100*(v[a][j]+rear[i][h][a][j])-high[j];
          v[a][j]+=shell[i][h][a][j];
        }
        if(!supply(C,w))return false;''')
    (folder/'back.hpp').write_text(a)
    a=(folder/'reach.hpp').read_text().replace('radius100.hpp','back.hpp')
    a=a.replace('high=base;', 'high=base; assert(k<=dim&&high[k-1]==0);high[k-1]=100;')
    (folder/'window.hpp').write_text(a)
    a=(folder/'reach.cpp').read_text().replace('reach.hpp','window.hpp')
    a=a.replace('k,base,ids,caps','k+1,base,ids,caps').replace('assert(k<=dim)','assert(k<dim)')
    (folder/'window.cpp').write_text(a)
if __name__=='__main__':full()
