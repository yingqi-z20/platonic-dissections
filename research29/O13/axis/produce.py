from tail import *
def cases(k):
 for j,S in enumerate(eligible(k)):
  assert list(cluster(k,S))==[(0,)*len(S)]
  def w(u,v):return abs(u[0]*v[0]-u[1]*v[1])
  T=sorted(S,key=lambda v:-sum(w(v,x)for x in S))
  yield j,T
if __name__=='__main__':
 for k in [13,17,19]:
  for j,T in cases(k):
   print(k,j,len(T),sum(p-q for p,q in T),*sum(T,()))
