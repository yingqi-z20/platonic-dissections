"""Independent replay for dimensions 5 and 6, without SAT dependencies."""
import sys, hashlib
from pathlib import Path
from subprocess import run
from time import monotonic
from verifyhigh import D,phases,rank,cones,records
from generate import bits,base
from sample import save
from tempfile import TemporaryDirectory

def sha(q):
    return hashlib.sha256(q.read_bytes()).hexdigest()
def compile_all(out):
    out.mkdir(exist_ok=True)
    progs={D/(m+'.cpp')for _,m,*_ in phases}
    progs.add(D.parent/'double'/'reduce.cpp')
    for p in sorted(progs):
        run(['c++','-std=c++17','-O3',str(p),'-o',str(out/p.stem)],check=True)
    L=list(base());assert len(L)==31744
    with TemporaryDirectory(dir=out) as folder:
        raw=Path(folder)/'raw'
        with raw.open('w')as f:
            print('s',4,len(L),1,file=f)
            for T in L:print(*map(bits,T),file=f)
            print(1,0,0,0,-5,3,2,-6,2,-2,file=f)
        with raw.open()as inp,(out/'red.out').open('w')as dst:
            run([str(out/'reduce')],stdin=inp,stdout=dst,check=True)
    print('tables',sha(out/'red.out'),flush=True)
    assert int((out/'red.out').read_text().splitlines()[0].split()[2])==13184
def redo(out,p,n):
    start=monotonic()
    waves=[(i,R,None)for i,R in enumerate(cones())if rank(R)>=5 and i%n==p]
    print('start',p,n,len(waves),flush=True)
    with TemporaryDirectory(dir=out) as w:
        tmp=Path(w)
        for name,prog,*args in phases:
            src,res,log=[tmp/stem for stem in ('input','output','status')]
            with src.open('w')as dst:
                for i,R,S in waves:
                    if S is None:print(i,len(R),*sum(R,()),file=dst)
                    else:save(i,R,S,dst)
            cmd=[out/prog,out/'red.out',*map(str,args[:3])]
            if name!='i':
                cmd.extend(['0','7504'])
                cmd.extend(map(str,args[3:])if len(args)>3 else ['next'])
            with src.open()as inp,res.open('w')as dst,log.open('w')as err:
                run(cmd,stdin=inp,stdout=dst,stderr=err,check=True)
            trimmed=[]
            with res.open()as dst,log.open()as lines:
                data=records(dst)
                for (i,R,S),line in zip(waves,lines,strict=True):
                    j,k,_a,_b,m,z,t=line.split()
                    assert int(j)==i and int(k)==len(R)
                    if int(m):
                        x,Y,W=next(data)
                        assert x==i and Y==R and int(m)==len(W)
                        assert W==sorted(set(W)) and 0<=W[0]<=W[-1]<13184
                        assert S is None or set(W)<=set(S)
                        trimmed.append((i,R,W))
                assert next(data,None)is None
            waves=trimmed
            print(name,len(waves),sum(len(W)for i,R,W in waves),sha(res),round(monotonic()-start,1),flush=True)
            if not waves:break
    with (out/f'base{p}.out').open('w')as f:
        for i,R,S in waves:save(i,R,S,f)
def compare(out,n):
    assert sha(D/'red.out')==sha(out/'red.out')
    ref=[z for p in range(4) for z in records((D/f'ad{p}.out').open())if rank(z[1])>=5]
    new=sorted(z for j in range(n)for z in records((out/f'base{j}.out').open()))
    print('rank five and six',len(new),sum(len(S)for i,R,S in new),new==ref)
    assert new==ref
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    path=Path(sys.argv[1]).resolve()
    if len(sys.argv)==2:compile_all(path)
    elif len(sys.argv)==3:compare(path,int(sys.argv[2]))
    else:redo(path,*map(int,sys.argv[2:]))
