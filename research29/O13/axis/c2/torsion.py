from pathlib import Path
s=Path('more.cpp').read_text()
s=s.replace('    if(abs(f[h])>=p){','''    bool lattice=false;
    if(abs(f[h])>=p){''')
s=s.replace('       if(h<0){++big;return true;}','''       if(h<0){
          lattice=true;h=0;
          for(int q=1;q<11;q++)if(abs(f[q])>abs(f[h]))h=q;
          assert(f[h]);
       }''')
s=s.replace('          int c=x[h];','''          int c=x[h];
          int m=f[h];
          if(lattice){
             // x and x+c*f have the same value. This also applies to a nonunit pivot.
             c=x[h]/f[h];
             m=1;
          }''')
s=s.replace('long long y=1LL*x[q]*f[h]-1LL*c*f[q];','long long y=1LL*x[q]*m-1LL*c*f[q];')
Path('torsion.cpp').write_text(s)
