"""Recheck partial edge tables, separately from the complete-join verifier."""
from faces import faces
from checkedge import Patch, A, B
from pathlib import Path
import gzip

def examine(t,H,path):
    tag,pair,w = path.stem.split('_')
    assert tag=='t34' and len(pair)==2
    i,j=map(int,pair)
    w=int(w)
    with gzip.open(path,'rt') as f:
        text=f.read()
    scratch=Path('tmp/verification')
    scratch.mkdir(parents=True,exist_ok=True)
    file=scratch/path.stem
    file.write_text(text.replace('?','-'))
    patch=Patch(t,H,i,j,0,w,file)
    e=patch.e
    assert e.g==1 and w>=e.reach+max(h.w for h in H)
    gaps=[0,0]
    for h in range(w+e.reach):
        for r in range(w+e.reach):
            for c in range(t.p):
                v=H[j].isB(r,c) if h>=w else H[i].isB(h,c) if r>=w else patch.kind[h,r,c]
                if v:assert min(h,r)>=t.s
                mask=0
                for g,d in enumerate(t.D):
                    if patch.selected(h,r,c,g):
                        assert not v and not mask>>A[g]&1
                        mask|=1<<A[g]
                    if patch.selected(h-d[i],r-d[j],(c-t.dc[g])%t.p,g):
                        assert v and not mask>>B[g]&1
                        mask|=1<<B[g]
                missing=(8 if v else 3)-bin(mask).count('1')
                assert missing>=0 and (not missing or max(h,r)<w)
                gaps[v]+=missing
    assert text.count('?')==gaps[0] and (gaps[1]-gaps[0])%11==0
    print(pair,w,'free A',gaps[0],'B',gaps[1],flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    t,H=faces(85,'r34','phase11/cert')
    for h in H:h.check()
    files=sorted(Path('phase11/checkpoints').glob('t34_*.gz'))
    assert len(files)==5
    for path in files:examine(t,H,path)
