from classes import *
from sat import act,wall
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
import numpy as np
def model(S,d=2,maxr=2,check=0,angle=0):
 # cone formal scaling L.
 t=(zero,(-1,-1,0),zero)
 def inside(q):return max(wall(q))<=0 and (not check or min(wall(q))>=-maxr)
 D=[[apply(h,v)for h in range(48)] for v in t]
 J=[tuple(unpack(y))for y in S]
 K=[h for h in range(48) if ev(h,1)==1]
 pts={}
 for a in range(d+1):
    for b in range(a+1):
     for c in range(min(b,a-b)+1):
        q=(-a,b,c)
        if (a-b-c)%2 or not inside(q):continue
        pts[q]=min(wall(q))>=-maxr
 index={};u=[];v=[];g=[];b=[]
 for q,must in pts.items():
    if not must:continue
    start=len(b)
    b+=[1]*48
    for i,T in enumerate(J):
      for h in range(48):
        p=lin(q,D[i][h],-1)
        if all(inside(lin(p,w[h]))for w in D):
            col=index.setdefault((ev(h,1),act(h,p)),len(index))
            for x in right(T,h):u.append(start+x);v.append(col);g.append(1)
 mat=coo_matrix((g,(u,v)),(len(b),len(index))).tocsr()
 p=linprog(np.zeros(len(index)),A_eq=mat,b_eq=b,bounds=(0,1),method='highs',options={'threads':1})
 print(d,maxr,check,len(b),len(index),p.success,flush=True)
 if p.success and angle:
    for key,id in index.items():
        if p.x[id]>0:print(key,round(p.x[id],6))
 return p
if __name__=='__main__':
 S=init()[7825]
 for x in range(2,18,2):
    model(S,x,x,1)
    model(S,x,x,0,angle=x==2)
