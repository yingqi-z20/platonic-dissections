from refine import *
def prepare(f,dst):
 for i,(m,W)in enumerate(tables(f)):
    V=W[-1:]+W[:-1]
    print(i,m,len(V),*sum(V,()),file=dst)
if __name__=='__main__':prepare(open('bins.out'),open('modp.in','w'))
def jobs(src,sg):
 W={}
 for l in src:
    i,m,n,*v=map(int,l.split());W[i]=(m,tuple(zip(v[::3],v[1::3],v[2::3])))
 for l in sg:
    i,p,*u=map(int,l.split());m,T=W[i]
    V=tuple(zip(u[::2],u[1::2]))
    assert p==3 and len(V)==len(T)
    yield i,m,T,V
def stats():
 C=Counter();cl=Counter();pairs=Counter()
 for i,m,T,V in jobs(open('modp.in'),open('modp.out')):
    C[m,len(T)]+=1
    Z=Counter();R=Counter()
    for j,(a,b)in enumerate(V):
        x,p,q=T[j]
        for k,(c,d)in enumerate(V[:j]):
           y,r,s=T[k]
           u=abs(x-y);w=min(u,13-u)
           if (a*c-b*d)%3:Z[w]+=1
    f=sum((a-b)%3==0 and(a+b)%3==0 for a,b in V)
    cl[f]+=1;pairs[tuple(sorted(Z.values()))]+=1
 print(C,cl,pairs.most_common(12))
