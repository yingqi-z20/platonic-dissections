"""Check all first subdivision stages, starting from the ad list."""
from split import *
from shutil import copyfile
from tempfile import TemporaryDirectory
from triangulate import write


def six(execute=False):
    src=list(cover(read('ad',6),1))
    print("six total",count(src),flush=True)
    with TemporaryDirectory(dir=Path.cwd()) as tmp:
        w=write(src,str(Path(tmp)/'d6'),4)
        for p in range(4):
            assert (Path(tmp)/f'd6{p}.in').read_bytes()==Path(f'd6{p}.in').read_bytes()
    rows=[list(records(open(f'd6{p}.in'))) for p in range(4)]
    for j in range(5):
        for p in range(4):
            name=Path(f'd6{p}{j}')
            if not execute:
                orig=Path(f'd6{p}.in' if j==0 else f'd6{p}{j-1}.out')
                copyfile(orig,name.with_suffix('.in'))
            rows[p]=cycle(rows[p],name,steps[j],execute)
        print('six',j,count(sum(rows,[])),flush=True)
    return sum(rows,[])

if __name__=='__main__':
    main(5,1,6,False)
    L=six()
    print(Counter((i,len(R),g)for i,R,S in L for g in S))
