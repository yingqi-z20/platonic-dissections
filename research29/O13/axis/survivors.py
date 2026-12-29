from selected import *
def leftovers():
 K={int(s.split()[0])for s in open('ideal2.log')if "yes" in s or "timeout"in s}
 from linear import possible
 for i,(k,A,R,n,E,L)in enumerate(possible()):
    if i in K:yield i,k,A,R,L
if __name__=='__main__':
 for i,k,A,R,L in leftovers():
   print(i,k[0],k[1],A,R,len(L))
