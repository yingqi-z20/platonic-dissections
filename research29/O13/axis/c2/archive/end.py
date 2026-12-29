from modp import *
def end(f,src,sg):
 data=list(jobs(src,sg))
 for line in f:
    num,x,y,d,*h=map(int,line.split())
    assert d==1
    i,m,T,V=data[num]
    H=h[x]+h[y]
    if any((h[j]*T[1][0]-h[1]*T[j][0])%13 for j in range(len(h))):continue
    assert gcd(*h)==1
    yield num,T,V,tuple(h),H
if __name__=='__main__':
 import sympy as sp
 Z=sp.Symbol('Z');G=Counter()
 for num,T,V,h,H in end(open('spaces.out'),open('modp.in'),open('modp.out')):
    p=sum(Z**x*a for x,(_,a,b)in zip(h,T))
    q=sum(Z**x*b for x,(_,a,b)in zip(h,T))
    star=lambda f:f.subs(Z,1/Z)
    R=sp.factor(star(p-q)/(p*star(p)-q*star(q)))
    G[H,str(p),str(q),str(R)]+=1
 print(len(G))
 for g,n in G.items():print(n,*g)
def write(f,src,sg,dst):
 for num,T,V,h,H in end(f,src,sg):
    assert all(p<=1 and q<=1 and abs(a)==p and abs(b)==q for (_,p,q),(a,b)in zip(T,V))
    L=sorted((w,s,c)for w,(a,b)in zip(h,V)for s,c in ((1,a),(-1,b))if c)
    print(num,*sum(L,()),file=dst)
