from middle import *
from split import count,cycle
from sample import records
from shutil import copyfile
from tempfile import TemporaryDirectory
def audit22():
    L=audit21()
    index={(i,tuple(R),S[0]):W for i,R,S,W in L}
    assert len(index)==len(L)
    with TemporaryDirectory(dir=D)as path:
        tmp=Path(path)
        center(tmp)
        for name in ['middle.cpp','mid.hpp','middle.hpp']:
            assert (tmp/name).read_bytes()==(D/name).read_bytes()
        write([x[:3]for x in L],str(tmp/'i22_'),4)
        for p in range(4):
            x=f'i22_{p}.in'
            assert (tmp/x).read_bytes()==(D/x).read_bytes()
    chunks=[list(records(open(f'i22_{p}.in')))for p in range(4)]
    for j,opt in enumerate([(9,200,87600,123,450),(11,221,349000,295,990)]):
        for p in range(4):
            if j==0:name=Path(f'i22_{p}')
            else:
                name=Path(f'i22_{p}b')
                copyfile(f'i22_{p}.out',name.with_suffix('.in'))
                for ext in ['.out','.log']:copyfile(f'i22_{p}.2'+ext,name.with_suffix(ext))
            chunks[p]=cycle(chunks[p],name,opt,False)
        print('stage',j,count(sum(chunks,[])),flush=True)
    return [(i,R,S,index[i,tuple(R),S[0]])for i,R,S in sum(chunks,[])]
if __name__=='__main__':
    from measured import measure
    L=audit22()
    measure(L)
