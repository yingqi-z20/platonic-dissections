from signheight import *
def motions(f,g):
 B=base(f)
 for l in g:
    k,u,a,m,p,q,v=l.split()
    m=int(m);i=int(u)
    L=tuple((h,e,1-2*((m>>(j-2))&1) if j>=2 else 1,b,int(c)) for j,((h,e,b),c)in enumerate(zip(B[i],"00"+v)))
    yield i,int(k),int(a),m,L
def shape(a,L):
 return tuple((h,e,s if a==1 or e>0 else -s,(2*c+3*(s*b<0))%6)for h,e,s,b,c in L)
def check():
 A=defaultdict(set)
 for i,k,a,m,L in motions(open('lift.in'),open('cut.out')):
    E=shape(a,L)
    print(i,k,a,m,''.join(('abcdef'if s==1 else'ABCDEF')[c]for h,e,s,c in E),end=" ")
    print(*[sorted({c for h,e,s,c in E if s==d})for d in [1,-1]])
    U=tuple(c for h,e,s,b,c in L)
    A[i,k,a,m].add(U);A[i,k,a,m].add(tuple((-x)%3 for x in U))
 for b,S in A.items():
    W=[(x,y)for x,y in product(S,repeat=2)if x!=y and tuple(-(u+v)%3 for u,v in zip(x,y))in S]
    if W:print('line',b,len(W))
if __name__=='__main__':check()
