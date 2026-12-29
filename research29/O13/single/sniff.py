from sample import *
s=Path('clip.hpp').read_text()
s=s.replace("if(pick<0)return true;",'''if(pick<0){
   cerr<<"fixed "<<work<<" "<<depth<<" "<<cone.k<<" "<<cone.rays.size()<<" "<<storage.size()<<" "<<trail.size()<<endl;
   for(auto &o:cone.rays){
      cerr<<"ray ";
      for(int h=0;h<k;++h)cerr<<o.w[h]<<" ";
      for(int g=1;g<3;++g)for(int j=0;j<3;++j){
          long long z=0;for(int h=0;h<k;++h)z+=o.w[h]*b.t[g][h][j];
          cerr<<z<<" ";
      }
      cerr<<endl;
   }
   return true;
}''')
Path('sniff.hpp').write_text(s)
Path('sniff.cpp').write_text(Path('clip.cpp').read_text().replace('clip.hpp','sniff.hpp'))
with open("sniff.in","w")as out:
 for j in range(2):
    for i,R,S in records(open(f'trace{j}.in')):
       save(i,R,S[:2],out)
