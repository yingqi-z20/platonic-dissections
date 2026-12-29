from lowprime import *
from cut import period,cond
def classify(table,f):
 for line in f:
    i,d,e,t,n,*v=line.split()
    i=int(i);V=table[i]
    if n!='1':
       yield 'many',line;continue
    h=list(map(int,v))
    assert len(h)==len(set(h))==len(V) and min(h)==0 and h[0]==0 and gcd(*h)==1
    if not any(all((k*x-a)%13==0 for k,(a,_,_)in zip(h,V))for x in range(1,13)):
       yield 'label',line;continue
    U=[k for k,(x,p,q)in zip(h,V) if p!=q]
    H=min(U)+max(U)
    a,b=[p-q for k in (min(U),max(U)) for x,p,q in (V[h.index(k)],)]
    if max(h)>=H or a*b<=0 or a%b:
        yield 'end',line;continue
    L=[(k,s,1)for k,(x,p,q) in zip(h,V)for s in ([1]*p+[-1]*q)]
    if not cond(L,H):yield 'D',line;continue
    r=period(H,L)
    if not r:yield 'period',line;continue
    yield 'possible',(line,L,H,r)
if __name__=='__main__':
 R=Counter()
 for key,l in classify(readtab(open('modp.in')),sys.stdin):
    R[key]+=1
    if key in ('many','possible'):print(key,l)
 print(R,file=sys.stderr)
