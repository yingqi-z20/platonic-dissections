from pathlib import Path
s=Path('front.hpp').read_text().replace('    assert(match);','''    assert(match);
    // Each support here is a linear lower bound for 20*N, valid on the entire cone.
    for(int&x:high)x*=11;
    auto score=[](const Sgn&a){return accumulate(a.begin(),a.end(),0);};
    for(int i=0;i<3;i++)for(int j=0;j<3;j++)for(int h=0;h<48;h++){
        Sgn v{};
        for(int x=0;x<k;x++)v[x]=13*(b.d[i][j][h][x][0]+b.d[i][j][h][x][1]);
        if(score(v)>score(high))high=v;
    }''').replace('s[j]=-s[j]-high[j]','s[j]=-10*s[j]-high[j]')
Path('radius.hpp').write_text(s)
for tag,exe in [('gate','wider'),('branch','deeper')]:
 s=Path(tag+'.hpp').read_text().replace('front.hpp','radius.hpp')
 Path(exe+'.hpp').write_text(s)
 Path(exe+'.cpp').write_text(Path(tag+'.cpp').read_text().replace(tag+'.hpp',exe+'.hpp'))
