"""Regenerate and replay both four-group finite searches using one process at a time."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from subprocess import run,PIPE
from shutil import copyfile
from time import monotonic
from kernel import create
from family import groups, bits, A4
D=Path(__file__).resolve().parent

def prepare(tmp):
    copyfile(D/'orbit.cpp',tmp/'orbit.cpp')
    create(tmp)
    run(['c++','-std=c++17','-O3','-I',str(D.parent/'certificate'),str(tmp/'orbit.cpp'),'-o',str(tmp/'orbit')],check=True)

def batch(tmp,mode,name,*args):
    p=run([sys.executable,'-B',str(D/name),*map(str,args)],stdout=PIPE,stderr=PIPE,text=True,check=True)
    q=run([str(tmp/mode)],input=p.stdout,text=True,stdout=PIPE,stderr=PIPE,check=True)
    assert not q.stdout.strip()
    head=list(map(int,p.stdout.splitlines()[0].split()))
    n=head[2]
    if mode=='try':
        assert head[3]==bits(A4())
        nt=head[1]
    else:
        assert head[0]==bits([h for h in groups()if len(h)==24][args[0]])
        nt=int(q.stderr.splitlines()[0].split()[1])
    last=q.stderr.splitlines()[-1].split()
    assert n>0 and last[0]==f'{n}/{n}' and int(last[1])==n*nt and last[-2]=='0'
    print(name,*args,'shifts',n,'tables',nt,'pairs',n*nt,'left',last[-2],flush=True)
    return n*nt

def verify(tmp):
    t=monotonic()
    prepare(tmp)
    n=sum(batch(tmp,'try','coset.py',spec,b,b-2 if b>4 else 0) for b in (4,6,8)for spec in ('4333','4432'))
    print('A4 total',n,round(monotonic()-t,2),flush=True)
    assert n==27683904
    r=sum(batch(tmp,'orbit','orbit.py',index,spec,4,0) for spec in ('4333','4432','6322','8221','8311','6421','6331')for index in range(3))
    print('order 24 total',r,round(monotonic()-t,2),flush=True)
    assert r==824602416
    print('checked',n+r,flush=True)
if __name__=='__main__':
    with TemporaryDirectory(dir=D)as tmp:verify(Path(tmp))
