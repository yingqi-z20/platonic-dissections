from coset import *
def sizespec(t):
 return tuple(map(int,t))
def run(hidx,ty,b,n):
 H=[h for h in groups()if len(h)==24][int(hidx)]
 T=sizespec(ty)
 count=next((i for i,t in enumerate(ty[::-1])if t!=ty[-1]),len(ty))
 last=max(1,len(ty)-count)
 def possible24(V):
    return sum(int(x)*a for x,a in zip(ty,active(V)))>=12
 Q=[v for v in shifts(len(ty)-1,b,last=last,n=n)if possible24(v)]
 print(bits(H),len(T),len(Q))
 for k in T:
    D=[s for s in cosets(k)if set(s)<=set(H)]
    print(len(D),*map(bits,D))
 for z in Q:print(*sum(z,()))
if __name__=='__main__':run(sys.argv[1],sys.argv[2],*map(int,sys.argv[3:]))
