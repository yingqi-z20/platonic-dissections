from stage19 import *
from triangulate import star
def descend(L):
    for i,R,S in L:
        for V in star(R[1:],1):
            yield i,[R[0]]+V,S
def extra():
    return list(descend(records(open('b515.out'))))

def build():
    L=extra()
    print(count(L))
    write(L,'k5',1)
    W=sorted(six(),key=lambda z: (-len(z[1]),-len(z[2])))
    print(write(W,'k6',4))

if __name__=='__main__':build()

def audit(execute=False):
    src=[extra(),sorted(six(execute),key=lambda z:(-len(z[1]),-len(z[2])))]
    groups=[]
    for d,L,n,js in [(5,src[0],1,range(6)),(6,src[1],4,[5])]:
        with TemporaryDirectory(dir=Path.cwd())as path:
            tmp=Path(path)
            write(L,str(tmp/f'k{d}'),n)
            for i in range(n):assert (tmp/f'k{d}{i}.in').read_bytes()==Path(f'k{d}{i}.in').read_bytes()
        chunks=[list(records(open(f'k{d}{i}.in')))for i in range(n)]
        print('input',d,count(sum(chunks,[])),flush=True)
        for j in js:
            for i in range(n):
                f=Path(f'k{d}{i}{j}')
                if not execute:copyfile(f'k{d}{i}.in'if j==js[0]else f'k{d}{i}{j-1}.out',f.with_suffix('.in'))
                chunks[i]=cycle(chunks[i],f,steps[j],execute)
            print('checked',d,j,count(sum(chunks,[])),flush=True)
        groups.append(sum(chunks,[]))
    return groups
