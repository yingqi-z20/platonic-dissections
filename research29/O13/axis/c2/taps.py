from raycheck import *
def prep(table,f):
 for j,s in enumerate(f):
    i,d,e,t,n,*v=s.split();n=int(n)
    L=table[int(i)];assert len(v)==n*len(L)
    print(j,n,*(u for k,(x,p,q) in enumerate(L) for w in [1]*p+[-1]*q for u in [w]+v[n*k:n*(k+1)]))
if __name__=='__main__':prep(readtab(open('modp.in')),sys.stdin)
