from width import *
def quick(h,r,u,v,w):
    V=[];J=[];K=[];D0=[];F=[]
    p=(11+r)//2
    for t,s in ((u,p),(v,11-p)):
        V.extend([2*w[0]+2*t>=h]*s)
        J.extend([sum(max(h-4*a,0) for a in w[:2])<=t*4]*s)
        K.extend([V[-1] and 4*w[1]>=h and 4*t<=h]*s)
        D0.extend([sum(max(h-8*a,0) for a in w)<=t*8]*s)
        F.extend([sum(max(h-6*a,0) for a in w[:3])<=t*6]*s)
    if sum(V)<4 or sum(J)<6:return False
    if not any(D0) or not any(F):return False
    if w[1]*4<h:
        if sum(x or y for x,y in zip(V,J))<10:return False
    return True
if __name__=='__main__':
    for h in [22,33,44,55]:
        S=list(boxes(h,3));A=[q for q in S if quick(h,3,*q)]
        print(h,len(S),len(A),Counter((u,v) for u,v,w in A).most_common(12),Counter(w[1] for u,v,w in A))
