from transfer import *
def cand(q,k=6,m=2):
  if not q:
    yield singleton()
    return
  for s in [1 if q<=3 else -1,-1 if q<=3 else 1]:
    for t in combinations(product([0],range(m,k),range(2)),(q*s)%7):
        yield s,frozenset(t)
def fmt(h):return ('+'if h[0]==1 else '-')+''.join(str(2*y+z) if 2*y+z<10 else chr(55+2*y+z) for x,y,z in sorted(h[1]))
def score(T,sl,k,m,q,budget,stop=100):
 sets=[S for S in T if len(S)%7 in (q,7-q)]
 sets.sort(key=len)
 top=[]
 for H in cand(q,k,m):
      cnt=0
      for S in sets:
        a,b=(H,singleton()) if len(S)%7==7-q else (singleton(),H)
        z=solve(sl,S,a,b,budget)
        if not z:break
        cnt+=1
      top.append((cnt,H))
      if len(top)>=stop and all(t[0]==len(sets)for t in top[-stop:]):break
 top.sort(reverse=True,key=lambda t:t[0])
 print(q,len(sets),[(n,fmt(h))for n,h in top[:6]],sl.nodes,flush=True)
 return [h for n,h in top if n==len(sets)]
def go(lo=14,hi=18,k=6,m=2,budget=1000):
 T=list(cases(lo,hi,3*(alpha-1))) if lo>10 else list(armsets(lo))
 with Solver()as sl:
    H=[[singleton()]]+[score(T,sl,k,m,q,budget)for q in range(1,7)]
    if not all(H):return
    A=[h[0]for h in H]
    print(list(map(fmt,A)),flush=True)
    bench(A,sl,T,budget*2)
if __name__=='__main__':go(*map(int,sys.argv[1:]))
def parse(s):
 return (1 if s[0]=='+' else -1,frozenset((0,int(y,16)//2,int(y,16)%2)for y in s[1:]))
H0=list(map(parse,'+ +9 +46 +456 +4567 -46 -4'.split()))
def profile(T,H=H0,budget=1000):
 t0=monotonic()
 T=list(T)
 print(len(T),min(map(len,T)),max(map(len,T)),flush=True)
 bad=[]
 with Solver()as sl:
    for i,S in enumerate(T):
       for q in range(7):
          j=(len(S)+q)%7
          if not (z:=solve(sl,S,H[q],H[j],budget)):
            bad.append((i,len(S),q,j,z))
       if i%250==0:print(i,len(bad),sl.nodes,round(monotonic()-t0,2),flush=True)
    print('bad',len(bad),Counter((t,j,u)for i,l,t,j,u in bad).most_common(20),bad[:20],sl.nodes,round(monotonic()-t0,2),flush=True)
    return bad
