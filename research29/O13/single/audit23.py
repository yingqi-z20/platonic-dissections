from shield import *
def audit23():
    L=list(sequence())
    with TemporaryDirectory(dir=D)as path:
        tmp=Path(path)
        build(tmp)
        for name in ['shield.hpp','shield.cpp']:
            assert (tmp/name).read_bytes()==(D/name).read_bytes()
        write(L,str(tmp/'i23_'),4)
        for p in range(4):
            x=f'i23_{p}.in'
            assert (tmp/x).read_bytes()==(D/x).read_bytes()
    ans=[]
    for b in range(2):
        chunks=[list(records(open(f'i23_{p}.in')))for p in range(4)]
        for j,opt in enumerate([(8,213,78000,128,462),(12,236,380000,290,994)]):
            for p in range(4):
                name=Path(f'i23_{p}_{b}_{j}')
                for ext in ['.in','.out','.log']:
                    base=f'i23_{p}'
                    if ext=='.in':
                        f=base+('.in'if j==0 else f'.{b}.out')
                    else:f=base+f'.{b}'+('b'if j else '')+ext
                    copyfile(f,name.with_suffix(ext))
                chunks[p]=cycle(chunks[p],name,opt,False)
            print('option',b,'stage',j,count(sum(chunks,[])),flush=True)
        ans.append(sum(chunks,[]))
    print('distinct regions',len(set((i,tuple(R))for i,R,S in sum(ans,[]))),flush=True)
    return ans
if __name__=='__main__':audit23()
