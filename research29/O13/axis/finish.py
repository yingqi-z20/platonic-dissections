from sparse import *
from height import *
def check(A,a,d=2):
 stat=[0]*4
 for R in supports(a):
    stat[0]+=1
    if not checks(A,R):continue
    stat[1]+=1
    E=reduce(linforms(a,A,R)[1])
    if E is None:continue
    stat[2]+=1
    if reject(E,d):continue
    stat[3]+=1
 return tuple(stat)
def strong(a):return a[:2]==(2,1)or a[-2:]==(1,2)
if __name__=='__main__':
 S={}
 for j,a,T,h,g,z in exact():
    if h*h*40<=g*g or strong(a) and h*h*20<=g*g:continue
    A=tuple((abs(x-z[0]),)for x in z[:len(a)])
    if (a,A)not in S:
        S[a,A]=check(A,a)
        print(j,h,g,a,A,S[a,A],flush=True)
 print('total',len(S))
