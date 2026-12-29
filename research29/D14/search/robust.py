from offset import *
import random
def family():
 return [list(map(parse,s.split())) for s in ['+','+1 +9 +4 +5 +7 +2 +3 +0 +6 +8','+46 +45 +59 +67 +68 +79 +01 +23 +24 +35 +12','+012 +456 +457 +468 +79B +013 +024 +135 +357 +123','+0123 +4567 +5689 +456B +457B -468 -579 -024 -135','-46 -56 -67 -68 -57 -13 -02 -01 -23 -35 +01237','-0 -4 -5 -1 -2 -3 -6 -7 -8 -9']]
def universal(T,H,budget=1200,verbose=False,save=False):
 sol={}
 t0=monotonic()
 R=random.Random(123)
 T=list(T)
 for _ in range(1):
    R.shuffle(T)
 T.sort(key=len)
 if save:out={}
 with Solver()as sl:
    for rnd in range(20):
       print('start',rnd,'sizes',list(map(len,H)),'nodes',sl.nodes,'secs',round(monotonic()-t0,2),flush=True)
       fail=False
       for q in [0,1,2,3,4,5,6]:
          if not H[q]:
             print('empty',q)
             return H
          for f in H[q][:]:
             U=sorted(T,key=lambda S:len(H[(len(S)+q)%7]))
             cnt=0
             for S in U:
                j=(len(S)+q)%7
                if (S,f) in sol and sol[S,f]in H[j]:
                   cnt+=1
                   continue
                for g in H[j]:
                   if (z:=solve(sl,S,f,g,budget)):
                      sol[S,f]=g
                      if save:out[S,f]=(g,z)
                      cnt+=1
                      break
                else:
                   fail=True;H[q].remove(f)
                   if verbose:print('rm',q,fmt(f),cnt,len(S),j,list(map(fmt,H[j])),flush=True)
                   break
             if verbose and cnt==len(T):print('OK',q,fmt(f),cnt,sl.nodes,flush=True)
             if not H[q]:return H
       print('end',rnd,[list(map(fmt,J))for J in H],len(sol),sl.nodes,round(monotonic()-t0,2),flush=True)
       if not fail:
          if save:return H,out
          return H
 return H
def go(m=6,budget=1200):
 T=list(armsets(m))
 H=family()
 universal(T,H,budget,True)
if __name__=='__main__':go(*map(int,sys.argv[1:]))
