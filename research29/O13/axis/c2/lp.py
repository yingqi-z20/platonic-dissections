from angle import *
from itertools import product
import numpy as np
from scipy.optimize import linprog
from math import sqrt
def world(u,v,G,E):
 M=u*u+v*v; z=np.array([u,v,0])/sqrt(M)
 basis=np.array([np.array([v,-u,0])/sqrt(M),np.array([0,0,1])]).T
 def O(s,c):
    a=[2,1,-1,-2,-1,1][c]/2;b=[0,1,1,0,-1,-1][c]*sqrt(3)/2
    return np.array([[a,b],[-s*b,s*a]])
 A=np.array([1.,0.,0.])
 W=np.array([O(s,c) for t,e,s,c in E])
 N=np.array([basis@R@basis.T+np.outer(z,z) for R in W])
 F=np.array(list(product([-1,1],repeat=3)))
 Y=A-np.outer([h*2/G/sqrt(M)for h,e,s,c in E],z)
 dim=2*(len(E)+1)
 D=np.zeros((len(E),3,dim))
 for j in range(2,len(E)):D[j,:,2*j:2*j+2]=basis
 H=12*2/G
 L=np.zeros((3,dim));L[:,-2:]=basis
 U=-2*A+H/sqrt(M)*z
 P=np.array([A]+[A+2/G/(u-b@z*sqrt(M))*(b-A)for b in [np.array([0.,c,d])for c,d in [(1,0),(-1,0),(0,1),(0,-1)]]])
 cap0=np.max(((P-A)@N.transpose(0,2,1))@F.T,axis=1)
 def rows(D,Y):
   return (F@D).reshape(-1,dim),(1-Y@F.T).ravel()
 R=[((F@D).reshape(-1,dim),(1-Y@F.T-cap0).ravel()),rows(D+N@L,Y+N@U)]
 def target(j,k):
   V=np.array([0.,1.,0.])if k in [0,1]else np.array([0.,0.,1.])
   V=V*((-1)**k)*E[j][1]
   return rows(D-N@N[j].T@D[j],Y+N@N[j].T@(V-Y[j]))
 def ok(R):
   a,b=zip(*R)
   return linprog(np.zeros(dim),A_ub=np.vstack(a),b_ub=np.hstack(b),bounds=(None,None),method='highs').success
 if not ok(R):return 'start'
 J=[]
 for k in [2,3,0,1]:
    U=[j for j in range(len(E))if ok(R+[target(j,k)])]
    if not U:return 'none'+str(k)
    J.append((U,k))
 J.sort(key=lambda a:len(a[0]))
 def go(R,i):
    if i==4:return []
    U,k=J[i]
    for j in U:
       T=R+[target(j,k)]
       if ok(T):
          w=go(T,i+1)
          if w is not None:return [(k,j)]+w
    return None
 V=go(R,0)
 if V is not None:return V
 return 'joint'+str([len(z)for z,k in J])
if __name__=='__main__':
 M=list(motions(open('lift.in'),open('cut.out')))
 for u,v in [(2,1),(3,2),(3,1),(4,3),(5,4),(5,3),(8,7),(10,1),(4,1),(5,2),(22,21)]:
   for g in [13,26]:
     L=[]
     for j,(i,k,a,m,T)in enumerate(M):
        if g%k:continue
        E=shape(a,T);Z=world(u,v,g,E)
        L.append('ok'+str(j)if isinstance(Z,list)else Z)
     print(u,v,g,Counter(L),flush=True)
