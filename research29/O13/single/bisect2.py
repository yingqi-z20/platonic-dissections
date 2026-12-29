from sample import *
def divided(V):
 for i,R,S in V:
   if len(R)<2:yield i,R,S;continue
   assert len(R)==2
   q=tuple(a+b for a,b in zip(*R));g=gcd(*q)
   q=tuple(x//g for x in q)
   for r in [[q],[R[0],q],[q,R[1]]]: yield i,r,S
if __name__=='__main__':
 import sys
 for i,R,S in divided(records(sys.stdin)):save(i,R,S,sys.stdout)
