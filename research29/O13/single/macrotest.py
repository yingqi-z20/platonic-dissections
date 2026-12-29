from generate import *
def probe(A=24,d=2):
    r=(0,0,0,-A-1,-A+1,-2,-1,1,0)
    s=(0,0,0,-1,-1,0,0,0,0)
    for u in [(-1,1,0),(-1,0,0),(-2,1,1),(-3,1,0)]:
       for v in product(range(-d,d+1),repeat=3):
         if sum(v)%2 or u[1]==u[2]and v[1]<v[2]:continue
         p=lin(scale(u,A),v,2)
         if max(wall(p))>0:continue
         yield scale(r,2),scale(s,2),p,u
if __name__=='__main__':
 for j,(r,s,p,u)in enumerate(probe()):print(j,2,*r,*s,*p,*u,1,7825)
