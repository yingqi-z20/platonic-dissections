from orderedproof import *
if __name__=='__main__':
    f=sys.argv[1];n=int(sys.argv[2]);lines=open(f).readlines();s=set()
    for i,l in enumerate(lines):
        *_,j,v,w,r1,r2,r3,r4=map(int,l.split())
        x=(j,sum(t>0 for t in (r1,r2,r3,r4)),max(r1,r2,r3,r4))
        if x in s or x[2]>n:continue
        t=time.time();s.add(x)
        R,H=parse(l)
        for mode in sys.argv[3:]:
            if mode in ['all','mid','grid'] and len(R)>2:continue
            m,z,C=geometry(R,mode)
            print(i,x,mode,m,z,len(C),end=' ',flush=True)
            if z>90000:print('skip');continue
            a,b=solve((R,H),mode);print(a,b,round(time.time()-t,3),flush=True)
            if not a:break
