from pathlib import Path
D=Path(__file__).resolve().parent
def make(name="compact",dest="mass"):
    s=(D/(name+'.cpp')).read_text().replace('#include <fstream>','#include <fstream>\n#include "mass.inc"')
    s=s.replace('auto& c=caps.back();','''auto& c=caps.back();
       int oldscore=scorev(c.high);
       mass(c,S.at(input[a]),p,k);
       if(getenv("SHOWMASS"))cerr<<i<<" old "<<oldscore<<" new "<<scorev(c.high)<<endl;''')
    assert 'mass(c,' in s
    (D/(dest+'.cpp')).write_text(s)
if __name__=='__main__':
    make()
    make('rear','massback')
