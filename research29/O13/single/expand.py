from pathlib import Path
D=Path(__file__).resolve().parent
def expand(path=D):
 s=(path/'clip.hpp').read_text()
 s=s.replace('U bitno[144];','U bitno[144],cell[144];').replace('slot[j]=p.c[i][h];','slot[j]=p.c[i][h];cell[j]=p.mask[slot[j]];')
 s=s.replace('   int work;','''   int work,probes;
   vector<signed char> lifted,pending_position;
   int localid[48],stabilizer[8];
   #include "local.hpp"''')
 s=s.replace('   Bucket(const Problem','   int max_probes=260;\n   Bucket(const Problem')
 s=s.replace('trail.clear();work=0;','trail.clear();work=0;probes=max_probes;')
 s=s.replace('if(depth<=0||work>=budget)return true;','if(depth<=0||work>=budget)return lifting(t);').replace('if(pick<0)return true;','if(pick<0)return lifting(t);')
 assert s.count('return lifting(t);')==2
 (path/'expand.hpp').write_text(s)
 t=(path/'clip.cpp').read_text().replace('clip.hpp','expand.hpp').replace('vector<int>out;','if(argc>9)b.max_probes=atoi(argv[9]); vector<int>out;')
 (path/'expand.cpp').write_text(t)
if __name__=='__main__':expand()
