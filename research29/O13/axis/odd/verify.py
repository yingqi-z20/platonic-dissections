from pathlib import Path
from subprocess import run,PIPE
from tempfile import TemporaryDirectory
from time import monotonic
from contextlib import redirect_stdout
from collections import Counter
from targets import readtab,emit
import modp,lowprime
D=Path(__file__).resolve().parent

def check(tmp,p=17):
  def lines(file):
    return len((tmp/file).read_text().splitlines())
  def execute(exe,src,out,*args):
    with open(tmp/out,'w')as f:
       q=run([str(tmp/exe),*map(str,args)],cwd=tmp,check=True,stdout=f,stderr=PIPE,text=True,stdin=open(tmp/src) if src else None)
       print(exe,lines(out),q.stderr.strip().splitlines()[-1],flush=True)
       return q.stderr
  for prog in ('bins','prime','couple','angles'):
     src=D if prog!='bins' else D.parent/'c2'
     run(['c++','-O3','-std=c++17',str(src/(prog+'.cpp')),'-o',str(tmp/prog)],check=True)
  execute('bins',None,'bins.out')
  with open(tmp/'modp.in','w') as out:
     modp.prepare(open(tmp/'bins.out'),out)
  print('refinements',lines('modp.in'),flush=True)
  assert lines('modp.in')==26548
  execute('prime','modp.in','initial',p)
  execute('couple','initial','reduce','modp.in',p)
  tables=readtab(open(tmp/'modp.in'));count=Counter()
  lowprime.visited=0
  with open(tmp/'systems','w')as dst:
    for j,l in enumerate(open(tmp/'reduce')):
       tag,_,_,_,d,e,t=l.split();tag=int(tag)
       for B in lowprime.solve(tables[tag],int(d),int(e),tuple(map(int,t)),p):
          print(tag,d,e,t,len(B[0]),*sum(B,()),file=dst)
          count[len(B[0])]+=1
       if (j+1)%2000==0: print(j+1,count,lowprime.visited,flush=True)
  print('all systems',count,lowprime.visited,flush=True)
  with open(tmp/'angles.in','w') as f,redirect_stdout(f):emit(tables,open(tmp/'systems'))
  info=execute('angles','angles.in','angles.out',p,50000)
  assert int(info.strip().splitlines()[-1].split()[0])==lines('angles.in')
  assert lines('angles.out')==0
  if p==17:
     assert (lines('initial'),lines('reduce'),count,lines('angles.in'))==(23262,8900,{1:513,2:203},463)
  print('checked: least odd prime below',p,flush=True)
if __name__=='__main__':
  if not __debug__:raise RuntimeError('enable assertions')
  t=monotonic()
  with TemporaryDirectory(dir=D) as path:check(Path(path))
  print('seconds',round(monotonic()-t,2),flush=True)
