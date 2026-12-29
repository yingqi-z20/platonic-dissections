"""Create a stand-alone build tree.  Only pivot and search policies change."""
import argparse
import shutil
from pathlib import Path
import subprocess
import os

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[2]/'tetra7'
HEADERS='arc_group.hpp arc_lp.hpp arc_sign.hpp first_order.hpp four_a4.hpp'.split()

def replace_once(body, old, new):
    if body.count(old)!=1:
        raise ValueError(f'Unexpected number of source matches: {old}')
    return body.replace(old,new)

def prepare(directory, *, original=False, source=BASE, sanitize=False, replay='shard.cpp'):
    d=Path(directory).resolve()
    d.mkdir(parents=True,exist_ok=True)
    if d==source.resolve():
        raise ValueError('Use a separate build directory')
    for filename in HEADERS:
        shutil.copyfile(source/filename,d/filename)
    lp=(source/'pair_lp.hpp').read_text()
    four=(source/'finite_four.cpp').read_text()
    if not original:
        lp=replace_once(lp, 'struct ELP:LP{', 'inline bool ordered=false;\nstruct ELP:LP{')
        lp=replace_once(lp, 'iter<400;', 'iter<(ordered?2500:400);')
        lp=replace_once(lp, 'if(t<gap){k=j;gap=t;}', 'if(t<gap){k=j;gap=t;if(ordered)break;}')
        four=replace_once(four,'extra?70:30','extra?(ordered?2000:70):30')
        fallback = """
    if(s>=6 && a.depth>=11){
        ordered=true;
        s=attempt(true,false,.5,1.e-10,D);
        if(s>=6 && a.depth>=15) s=attempt(true,false,.2,1.e-11,D+1);
        ordered=false;
    }
"""
        four=replace_once(four,'    if(s<6){report.leaves++;return true;}',
                          fallback+'    if(s<6){report.leaves++;return true;}')
        four=replace_once(four,'if(a.depth>=16){','if(a.depth>=20){')
    (d/'pair_lp.hpp').write_text(lp)
    (d/'finite_four.cpp').write_text(four)
    cxx=os.environ.get('CXX','c++')
    options=['-O3','-std=c++17','-Wall','-Wextra','-ffp-contract=off']
    if sanitize:
        options+=['-fsanitize=undefined','-fno-sanitize-recover=undefined']
    exe=d/'audit'
    subprocess.run([cxx,*options,'-I',str(d),str(HERE/replay),'-o',str(exe)],check=True)
    return exe

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('--source',type=Path,default=BASE)
    p.add_argument('--original', action='store_true')
    p.add_argument('--sanitize', action='store_true')
    p.add_argument('--samples', action='store_true')
    opt=p.parse_args()
    prepare(opt.directory,original=opt.original,source=opt.source,sanitize=opt.sanitize,
            replay='samples.cpp' if opt.samples else 'shard.cpp')

