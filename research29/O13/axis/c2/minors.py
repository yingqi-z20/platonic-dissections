from angle import *
from itertools import combinations,permutations
from functools import reduce
def addp(a,b):
 r=Counter(a);r.update(b)
 return {k:v%P for k,v in r.items()if v%P}
def mul(a,b):
 r=Counter()
 for i,x in a.items():
    for j,y in b.items():r[i+j]+=x*y
 return {k:v%P for k,v in r.items()if v%P}
def clean(a):
 return {k-min(a):v%P for k,v in a.items()if v%P}
def gcdp(a,b):
 while b:
    while a and max(a)>=max(b):
       a=addp(a,mul(b,{max(a)-max(b):-a[max(a)]*pow(b[max(b)],-1,P)}))
    a,b=b,a
 if not a:return {}
 return clean(mul(a,{0:pow(a[max(a)],-1,P)}))
def div(a,b):
 c={}
 while a and max(a)>=max(b):
    d={max(a)-max(b):a[max(a)]*pow(b[max(b)],-1,P)}
    a=addp(a,mul(b,{k:-v for k,v in d.items()}))
    c.update(d)
 assert not a
 return clean(c)
def det(M):
 if len(M)==0:return {0:1}
 res={}
 for j,z in enumerate(M[0]):
    V=[a[:j]+a[j+1:]for a in M[1:]]
    if z:res=addp(res,mul({0:(-1)**j},mul(z,det(V))))
 return res
def make(L,r):
 M=[[{} for _ in range(4)]for _ in range(4)]
 for h,e,s,a in L:
    for i in range(4):
       k=(i//2)*2 if e==1 else (1-i//2)*2
       j=k+(i%2 if s==1 else 1-i%2)
       f=a if i%2==0 else -a
       M[i][j]=addp(M[i][j],{h if i<2 else -h:pow(r,f,P)})
 return M
def obstruction(L,prime,r):
 global P
 P=prime
 assert pow(r,3,P)==P-1 and r%P!=P-1
 M=make(L,r)
 a=det(M)
 assert not a
 M.append([{0:1}for j in range(4)])
 for k in (3,2,1):
    A={};B={}
    for u in combinations(range(4),k):
       for v in combinations(range(5),k):
          V=clean(det([[M[x][y]for y in u]for x in v]))
          if v[-1]<4:A=gcdp(A,V)
          else:B=gcdp(B,V)
    if A:
       return k,div(A,gcdp(A,B))
    assert not B
def periodp(A):
 B={0:1}
 if len(A)==1:return 1
 for j in range(1,1001):
    B=mul(B,{1:1})
    if max(B)>=max(A):
       B=addp(B,mul(A,{0:-B[max(A)]*pow(A[max(A)],-1,P)}))
    if B=={0:1}:return j
 return 0
if __name__=='__main__':
 for i,k,a,m,L in motions(open('lift.in'),open('cut.out')):
    E=shape(a,L)
    print(i,k,a,m,end=' ')
    for p,r in [(7,3),(13,4),(19,8),(31,6),(37,11)]:
        t,A=obstruction(E,p,r)
        print(t,max(A),periodp(A),end=' / ')
    print()
