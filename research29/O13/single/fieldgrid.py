from itertools import product
from collections import Counter
def sample(N):
    # numerator denominator 20.
    pts=[(1,2,4),(11,7,5),(14,13,10),(11,9,8),(17,6,4),(13,8,2),(18,10,5)]
    Q=set()
    for p in pts:
        for m in (0,1):
            for t in product((1,-1),repeat=3):
                a=[0]*3
                for x in range(-N,N+1):
                    for y in range(-N,N+1):
                        b=20*N-abs(20*x+p[0])-abs(20*y+p[1])
                        z0=(-b-p[2])//20+1
                        z0+=(m-x-y-z0)%2
                        z1=(b-p[2]-1)//20
                        n=(z1-z0)//2+1
                        if n<=0:continue
                        r=(t[0]*x+t[1]*y+t[2]*z0)%3
                        for j in range(min(n,3)):a[(r+j*2*t[2])%3]^=(n+2-j)//3%2
                Q.add((a[0]^a[2],a[1]^a[2]))
                if len(Q)>1:return True
                if Q!={(0,0)}:return True
    return False
if __name__=='__main__':
    print([n for n in range(1,41)if not sample(n)])
