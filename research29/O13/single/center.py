from four import *
from fractions import Fraction as F
from itertools import product

def add(u,v,k=1):return tuple(x+k*y for x,y in zip(u,v))
def dot(u,v):return sum(x*y for x,y in zip(u,v))
def mul(g,v):return tuple(v[abs(i)-1]*(1 if i>0 else -1)for i in G[I[g]])
def face(i):return (1,)+D4[i]
def info(s):
    A,B,C=[tuple(j for j in range(48)if mask>>j&1)for mask in map(int,open('red.out').readlines()[s+1].split())]
    H=closure(A+right(B,I[B[0]])+right(C,I[C[0]]))
    n,b,c=AX(s)
    assert all(mul(h,face(n))in (face(n),tuple(-x for x in face(n))) for h in H)
    return A,B,C,H,n,b,c

def X(R): return [tuple(-x for x in r[3:6])for r in R],[tuple(-x for x in r[6:9])for r in R]
def evaluate(R,s):
    A,B,C,H,n,b,c=info(s)
    V,W=X(R)
    def proj(U,i):return tuple(dot(face(i),v)for v in U)
    def geq(u,v):return all(x>=y for x,y in zip(u,v))
    def strict(u,v):return geq(u,v) and u!=v
    def positive(u):return strict(u,(0,)*len(u))
    # B may reach n only when Vb >= Wb or Vb=0.
    f=face(n);vc=proj(V,c);wc=proj(W,c)
    if not positive(wc)or not positive(proj(V,n)):return None
    if not positive(proj(V,b))or not strict(proj(W,b),proj(V,b)):return None
    assert all(rev(n,h)==b for h in B)
    assert all(rev(n,h)==c for h in C)
    def bounds(h,U):
        z=mul(h,f)
        offset=[add(v,mul(h,v),-1) for v in U]
        zero=(0,)*len(U)
        for j in range(4):
            t=dot(face(j),z);O=proj(offset,j)
            for Z in (proj(V,j),proj(W,j),tuple(2*x for x in wc) if j==c else zero):
                if t==-3:
                    if strict(Z,O):yield None;return
                else:yield tuple(F(6*(x-y),3+t)for x,y in zip(Z,O))
            if t==3:
                if positive(O):yield None;return
            else:yield tuple(F(6*x,3-t)for x in O)
    U=[]
    for T,L,M in ((V,A,[0]),(W,C,A),(V,B,H)):
        for h in M:
            Y=[]
            for g in L:
                if M==[0] and g!=0:continue
                w=P[I[g]][P[h][L[0]]]
                D=list(bounds(w,T))
                if None not in D:Y.append(max(D,key=sum))
            if not Y:return 'impossible'
            U.append((L==A and 'center'or ('C'if L==C else 'B'),min(map(sum,Y)),[tuple(min(Z)for Z in zip(*Y))]))
    return max(U,key=lambda u:u[1]), max(U,key=lambda u:sum(u[2][0]))
if __name__=='__main__':
 seen=set()
 for p in range(4):
  for i,R,[s]in records(open(f'i21_{p}.in')):
    if(i,s)not in seen:print(i,s,evaluate(R,s));seen.add((i,s))
