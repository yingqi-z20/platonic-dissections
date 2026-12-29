from robust import *
def go(m=6,w=6,budget=2500,extras=15):
 T=list(armsets(m))
 shortlist=[['+']]
 with Solver()as sl:
   for q in range(1,7):
      Sc=[]
      t0=monotonic()
      V=[S for S in T if (len(S)+q)%7==0]
      V.sort(key=len)
      W=[S for S in T if len(S)%7==q]
      W.sort(key=len)
      for f in cand(q,w,0):
         if len(f[1])>6:continue
         if all(solve(sl,S,f,singleton(),budget)for S in V):
            ok=0
            for i,S in enumerate(W):
               if solve(sl,S,singleton(),f,budget):ok+=1
               if i-ok>extras:break
            if ok>=len(W)-extras:Sc.append((ok,fmt(f)))
      Sc.sort(reverse=True)
      print('good',q,len(Sc),Sc,sl.nodes,round(monotonic()-t0,2),flush=True)
      shortlist.append([a for i,a in Sc])
      (path/f'rank{m}.json').write_text(json.dumps(shortlist))
def ranked(m,T=None,w=15,budget=3000):
 A=json.loads((path/f'rank{m}.json').read_text())
 H=[list(map(parse,a[:w])) for a in A]
 return universal(T if T is not None else armsets(m),H,budget,True)
if __name__=='__main__':go(*map(int,sys.argv[1:]))
