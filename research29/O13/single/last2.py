from generate import *
from sample import *
from satcomp import build,enrich
from sat import test
from classes import init
def extra(Exe,source,backends):
 T=init()
 for i,R,V in records(open(source)):
  assert len(R)==2
  for backend in backends:
   todo=V
   for d,c,cap in [(3,155,2000),(4,178,10000),(5,196,30000)]:
    rows,P,form=build(Exe,4,R,d,c)
    print(i,backend,d,c,'rows',len(rows),flush=True)
    enriched=enrich(rows,P,form,R,True)
    todo=[j for j in todo if test(rows,T[j],backend,cap,enriched)is not False]
    print(i,backend,d,c,len(V),len(todo),flush=True)
    if not todo:break
   if todo:print('open',i,todo,flush=True)
if __name__=='__main__':
 extra('./emit',sys.argv[1],sys.argv[2:]or ['cadical195','glucose4'])
