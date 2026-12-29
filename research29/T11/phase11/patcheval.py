"""Verify all joins, including the exterior width on each side."""
from faces import faces
from checkedge import Patch
from pathlib import Path
import sys
def check(file):
    v,ij,w=Path(file).name.split('.')[0].split('_')
    assert v=='e34' and len(ij)==2
    i,j=map(int,ij);assert 0<=i<j<4
    t,H=faces(85,'r34','phase11/cert')
    for h in H:h.check()
    e=Patch(t,H,i,j,0,int(w),file)
    assert e.e.g==1
    e.check()
if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions on')
    for file in sys.argv[1:] or sorted(Path('phase11/cert').glob('e34_*.sol')):
        check(file)
