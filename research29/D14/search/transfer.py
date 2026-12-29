from explore import *
def inlet(c):
 return {(y,z,2+x)for x,y,z in c}
def intervals(w=3):
  return [frozenset((0,y,z)for y in range(2)for z in range(2)if i>> (2*y+z)&1) for i in range(16)]
def candidates(sign,q,w=4):
 for t in combinations(product([0],range(w),range(2)),(q*sign)%7):
    yield sign,frozenset(t)
def alter(S,c,incoming):
 sign,H=c
 if incoming:
    if sign==1:
        assert not S&inlet(H)
        return S|inlet(H)
    elif { (y,z,1+x)for x,y,z in H}<=S:
        return S-{(y,z,1+x)for x,y,z in H}
 else:
    if sign==1:
        if H<=S:return S-H
    else:
        U={(x-1,y,z)for x,y,z in H}
        assert not S&U
        return S|U
def solve(sl,S,a,b,budget,mode=0):
 T=alter(S,a,True)
 if T is None:return False
 R=alter(T,b,False)
 if R is None or len(R)%7:return False
 return sl.solve(R,budget,mode)
def singleton():
 return 1,frozenset()
def bench(A,sl,T,budget,all=False):
    bad=[]
    for S in T:
        for t in range(7):
            j=(len(S)+t)%7
            if A[t] and A[j]:
                U=solve(sl,S,A[t],A[j],budget)
                if not U:
                   bad.append((len(S),t,j,U))
    print('bad',len(bad),Counter((t,j,u)for l,t,j,u in bad).most_common(20),sl.nodes,flush=True)
def armsets(m):
 for u,v,r in product(range(m,m+7),range(m,m+7),range(7)):
   yield frozenset(list(product(range(u),range(2),range(2)))+list(product(range(2),range(v),range(2)))+[(2+x,2+y,z)for x,y,z in Z[r]])
def approx(sl,T,q,w,budget=600):
 sets=[S for S in T if len(S)%7 in (q,7-q)]
 sets.sort(key=lambda S:len(S))
 top=[]
 for s in (1,-1):
   for H in candidates(s,q,w):
      cnt=0
      for S in sets:
        a,b=(H,singleton()) if len(S)%7==7-q else (singleton(),H)
        z=solve(sl,S,a,b,budget)
        if not z:break
        cnt+=1
      top.append((cnt,H))
      if cnt==len(sets):break
 top.sort(reverse=True,key=lambda t:t[0])
 print(q,len(sets),top[:3],sl.nodes,flush=True)
 return top[0][1]
def main(m=5,w=4,budget=1000):
 T=list(armsets(m))
 with Solver()as sl:
    A=[singleton()]+[approx(sl,T,q,w,budget)for q in range(1,7)]
    print(A,flush=True)
    bench(A,sl,T,budget*3)
if __name__=='__main__':main(*map(int,sys.argv[1:]))
