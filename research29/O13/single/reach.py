from pathlib import Path
from edge import D,add_edge
def generate(folder=D):
    add_edge(folder)
    a=(folder/'around.hpp').read_text()
    start=a.index('          bool use=')
    end=a.index('          F delta=',start)
    a=a[:start]+a[end:]
    a=a.replace('int boost=max(0,d-2);','int boost=max(0,d-3);')
    pos=a.index('      map<Key,int> vars;')
    a=a[:pos]+'''      // Further offsets on the axis and on the four edges.
      // The K-orbit of any edge reaches the other three.
      set<Sgn> depths;
      for(int a=0;a<3;a++)for(int h=0;h<48;h++)for(auto &v:shell[a][h]){
         if(mx(v)>0)depths.insert(v);
      }
      for(auto &v:depths)for(int w=1;w<=3;w++){
          F pt{};
          for(int j=0;j<k;j++){
            pt[j][0]=w==1?-v[j]:-v[j]/2;
            if(w==3)pt[j][1]=v[j]/2;
          }
          insert(pt,boost);
      }
''' +a[pos:]
    (folder/'reach.hpp').write_text(a)
    (folder/'reach.cpp').write_text((folder/'around.cpp').read_text().replace('around.hpp','reach.hpp'))
if __name__=='__main__': generate()
