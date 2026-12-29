from itertools import product
from collections import Counter
def possible(H,total,branch=120):
 Q=[(a,b,c,d)for a,b,c,d in product(range(H+1),repeat=4)if a+b+c+d==total]
 for a,b,c,d in Q:
    # forward a 0..2, b 1..3; reverse c 0..2,d 1..3
    for t in range(1,70):
        for u in range(1,71-t):
            v=70-t-u
            if b*v+d*t!=branch:continue
            if a*v+c*t+(b+d)*u!=branch:continue
            if b*t+d*v+(a+c)*u!=branch:continue
            if (d==0 and H%b)or (b==0 and H%d):continue
            # checking one orbit of the signed d stabilizer, fixed + direction, gives 6 labels
            feasible=[]
            for i,j,k in product(range(H+1),repeat=3):
                for I,J,K in product(range(H+1),repeat=3):
                    if b*k+d*I!=H or b*K+d*i!=H:continue
                    if a*k+c*I+b*j+d*J!=H or a*K+c*i+b*J+d*j!=H:continue
                    if b*i+d*K+a*j+c*J!=H or b*I+d*k+a*J+c*j!=H:continue
                    if a*i+c*K>H or a*I+c*k>H:continue
                    feasible.append((i,j,k,I,J,K))
            if feasible:yield t,u,v,(a,b,c,d),feasible
if __name__=='__main__':
 for n in range(5,8):
    print(n,list((t,u,v,c,len(f),f[:5])for t,u,v,c,f in possible(6,n)))
