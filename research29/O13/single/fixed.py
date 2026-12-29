from generate import *
from sample import *
from satcomp import grid
from sat import test
def check(source,backends):
 f=open('red.out')
 n=int(next(f).split()[2])
 S=[tuple(map(int,next(f).split()))for _ in range(n)]
 for i,R,V in records(open(source)):
  assert len(R)==1
  for backend in backends:
    todo=V
    for d in (3,4,6,8,10,12):
      if d>6 and any(sum(R[0][k:k+3])%2 for k in [3,6]):break
      rows,F=grid(R[0],4,d)
      todo=[j for j in todo if test(rows,S[j],backend,40000,F)is not False]
      print(i,backend,d,len(V),len(todo),flush=True)
      if not todo:break
    if todo:print('open',i,todo,flush=True)
if __name__=='__main__':
 check(sys.argv[1],sys.argv[2:]or ['cadical195','glucose4'])
