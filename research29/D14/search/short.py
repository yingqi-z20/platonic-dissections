from split import *
def fixed():
 return [list(map(parse,X))for X in [["+"], ["+B", "+4"], ["+8A", "+49", "+17", "+68"], ["+38A", "+46B", "+467", "+168", "+457", "+456"], ["-38A", "-08A", "+018A", "+0123"], ["-8A", "-0A"], ["-A", "-0", "-2"]]]
def query(sl,S,f,H,budget=2500,mode=0):
 q=len(f[1])*f[0]
 j=(len(S)+q)%7
 timeout=False
 for g in H[j]:
    if (z:=solve(sl,S,f,g,budget,mode)):return g,z
    if z is None:timeout=True
 return None if timeout else False
def bench_short(lo=14.25,hi=19.0,budget=2500):
 T=cases(lo,hi,3*(alpha-1))
 H=fixed()
 t0=monotonic()
 print('cases',len(T),min(map(len,T)),max(map(len,T)))
 with Solver()as sl:
    bad=[]
    for i,(S,(a,_,b,__ )) in enumerate(T.items()):
        for q,A in enumerate(H):
           for f in A:
              r=query(sl,S,f,H,budget)
              if not r:bad.append((i,len(S),fmt(f),(len(S)+q)%7,r))
        if i%40==0:print(i,len(bad),sl.nodes,round(monotonic()-t0,2),flush=True)
    print('final',len(bad),Counter((h,j,z)for i,s,h,j,z in bad).most_common(20),bad[:20],sl.nodes,round(monotonic()-t0,2),flush=True)
    return bad
if __name__=='__main__':bench_short(*map(float,sys.argv[1:3]),*map(int,sys.argv[3:]))
def shortset():
 H=fixed()
 H[4]=H[4][2:]
 return H
def bench_early(H,lo=14.25,hi=19.0,budget=2500):
 T=cases(lo,hi,3*(alpha-1))
 t0=monotonic()
 print('cases',len(T),min(map(len,T)),max(map(len,T)))
 with Solver()as sl:
    bad=[]
    for i,(S,(a,_,b,__ )) in enumerate(T.items()):
        for q,A in enumerate(H):
           for f in A:
              r=query(sl,S,f,H,budget)
              if not r:bad.append((i,len(S),fmt(f),(len(S)+q)%7,r))
        if i%100==0:print(i,len(bad),sl.nodes,round(monotonic()-t0,2),flush=True)
    print('final',len(bad),Counter((h,j,z)for i,s,h,j,z in bad).most_common(30),bad[:20],sl.nodes,round(monotonic()-t0,2),flush=True)
    return bad
