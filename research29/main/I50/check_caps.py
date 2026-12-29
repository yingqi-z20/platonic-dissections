"""Exact cap verifier. Uses only Python 3.10+ and a C++17 compiler."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from struct import unpack_from
from zlib import decompress
from check_paths import HERE,stamps
from phases import profile,roof

if not __debug__:
    raise RuntimeError("Run with assertions enabled, without -O")

def codes(data):
    off=0
    while off<len(data):
        i,n=unpack_from('<II',data,off)
        off+=8
        assert n<=5000 and off+n<=len(data)
        yield i,data[off:off+n]
        off+=n

def pure(rank,cell,L,data):
    alive={x for x,p in rank.items() if all(a<=b for a,b in zip(p,cell))}
    for l,d in enumerate(data[:L]):
        top=roof(l)
        cols=[(i,j) for i,z,j,k in alive if z==l and k==top]
        assert min(i for i,j in cols)>=9
        base=min(i+j for i,j in cols)
        end=max(j for i,j in cols)
        for (y,z),n in zip(((4,9),(8,5)),((),(3,3),(2,),(3,),(2,2))[d]):
            for h in range(n):
                j=end-z+h
                alive.remove((base+y+h-j,l,j,top))
    s0,s1=stamps()
    order=iter(sorted(alive))
    for tag in data[L:]:
        i,l,j,k=next(t for t in order if t in alive)
        for di,dj,dk in (s0+s1)[tag]:
            nl=l+max(0,i+di-9)-max(0,i-9)-(tag//42)*di
            alive.remove((i+di,nl,j+dj,k+dk))
    assert not alive

def verify(datasets,partial=False):
    with TemporaryDirectory() as folder:
        where=Path(folder)
        exe=where/'caps'
        run(['c++','-O3','-std=c++17',str(HERE/'check_caps.cpp'),'-o',str(exe)],check=True)
        with open(where/'index','w') as out, open(where/'codes','wb') as blob:
            for T in stamps():
                for t in T:
                    print(*(x for v in t for x in v),file=out)
            print(len(datasets),file=out)
            for L,entries in datasets.items():
                rank,cells=profile(L)
                print(f'L={L}: {len(cells):,} nonempty cells, {len(rank):,} candidate sites.',flush=True)
                if not partial:
                    assert sorted(entries)==list(range(len(cells)))
                print(L,len(rank),len(entries),*(roof(i) for i in range(L)),file=out)
                for x in sorted(rank):
                    print(*x,*rank[x],file=out)
                for t,(i,row) in enumerate(sorted(entries.items())):
                    assert 0<=i<len(cells)
                    print(i,len(row),*cells[i],file=out)
                    if t==0 or t==len(entries)-1 or i%4096==0:
                        pure(rank,cells[i],L,row)
                    blob.write(row)
        with open(where/'index') as stream:
            run([str(exe),str(where/'codes')],stdin=stream,check=True)

def main():
    files={}
    for L in (3,5):
        records={}
        for i, data in codes(decompress((HERE/f'cap{L}.z').read_bytes())):
            assert i == len(records), 'duplicate, missing or unordered record'
            records[i] = data
        files[L]=records
    verify(files)

if __name__=='__main__':
    main()
