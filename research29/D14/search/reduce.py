from robust import *
from ast import literal_eval
from time import monotonic
import re
def fromlog(file='robust16.log'):
 txt=(path/'logs'/file).read_text()
 H=literal_eval(re.findall(r'end \d+ (\[\[.*?\]\]) ',txt)[-1])
 return [list(map(parse,A))for A in H]
def desc(H):return [list(map(fmt,a))for a in H]
def shrink(m=6,budget=4000):
 T=list(armsets(m))
 t0=monotonic()
 H=fromlog()
 C={}
 with Solver()as sl:
    def get(S,f,g):
       if (S,f,g)not in C:
          C[S,f,g]=bool(solve(sl,S,f,g,budget))
       return C[S,f,g]
    good={}
    def clean(A):
       change=True
       while change:
          change=False
          for q in range(7):
             for f in list(A[q]):
                for S in T:
                   j=(len(S)+q)%7
                   if (S,f) in good and good[S,f]in A[j]:continue
                   for g in A[j]:
                     if get(S,f,g):good[S,f]=g;break
                   else:
                     A[q].remove(f);change=True
                     if not A[q]:return None
                     break
       return A
    H=clean(H)
    assert H
    print('start',desc(H),sl.nodes,round(monotonic()-t0,2),flush=True)
    rng=random.Random(42)
    best=1000
    for rnd in range(32):
       A=[a[:] for a in H]
       trial=[(q,f)for q in range(1,7)for f in A[q]]
       if rnd:rng.shuffle(trial)
       else:trial=trial[::-1]
       for q,f in trial:
           if len(A[q])==1 or f not in A[q]:continue
           B=[b[:]for b in A];B[q].remove(f)
           if clean(B):A=B
       n=sum(map(len,A))
       size=sum((max([y for _,y,_ in g]+[0]))for a in A for s,g in a)
       neg=sum(1 for a in A for s,g in a if s<0)
       score=n*100+size+neg
       print('round',rnd,n,score,desc(A),sl.nodes,round(monotonic()-t0,2),flush=True)
       if score<best or not rnd:
          best=score
          (path/'small.json').write_text(json.dumps(desc(A)))
if __name__=='__main__':shrink(*map(int,sys.argv[1:]))
