from sample import *
def verify(stage,initial):
 L=Counter();W=Counter();Z={}
 for j in range(4):
  src={i:(R,S)for i,R,S in records(open(f'{initial}{j}.out'))if len(R)>=(4 if stage in ("m","n","o","p","s") else 3)}
  dest={i:(R,S)for i,R,S in records(open(f'{stage}{j}.out'))}
  assert set(dest)<=set(src)
  n=p=0
  for i,line in zip(src,open(f'{stage}{j}.log'),strict=True):
   r,k,m,a,c,counts,t=line.split()
   assert int(r)==i
   R,S=src[i];R1,V=dest.get(i,(R,[]))
   assert R1==R and int(k)==len(R) and set(V)<=set(S) and V==sorted(set(V)) and int(c)==len(V)
   n+=len(S);p+=len(V);assert counts==f'{p}/{n}'
   if V:
    Z[i]=(R,V)
    L[len(R)]+=1;W[len(R)]+=len(V)
 print(stage,sum(L.values()),sum(W.values()),dict(L),dict(W))
 return Z
if __name__=='__main__':
 verify('k','j');verify('l','k')
