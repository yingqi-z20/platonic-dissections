from coarse import *
def labels():
 for i,(m,b,U) in enumerate(read()):
    for e in range(1,2+(11-2*m+b.bit_count())//2):
       if 11-2*m+b.bit_count()-2*(e-1)<0:continue
       for v in choices(m,U,e):yield i,m,b,e,v
if __name__=='__main__':
 n=Counter()
 with open('lb.in','w')as f:
    for i,m,b,e,v in labels():
       n[m,e]+=1;print(i,m,b,e,*v,file=f)
 print(n)
