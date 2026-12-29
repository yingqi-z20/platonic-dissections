from robust import *
def filter1(m=6,w=6,budget=1500,ma=4):
 T=list(armsets(m))
 with Solver()as sl:
    for q in (4,5,6):
      H=[]
      t0=monotonic()
      V=[S for S in T if (len(S)+q)%7==0]
      V.sort(key=len)
      for f in cand(q,w,0):
         if len(f[1])>ma:continue
         if all(solve(sl,S,f,singleton(),budget)for S in V):
            H.append(fmt(f))
      print('good',q,len(H),H,sl.nodes,round(monotonic()-t0,2),flush=True)
if __name__=='__main__':filter1(*map(int,sys.argv[1:]))
