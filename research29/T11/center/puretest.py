from pure import *
def run(lo,hi,k):
    t=Pure(lo,hi)
    shifts=[(0,0,0),(4,0,0),(0,4,0),(0,0,4)]
    P={tuple(t.coord(v,v//4+j) for v,j in zip(H,R)) for H in shifts for R in product(range(k+1),repeat=3) if sum(R)<=k}
    W=shrink(t,P,budget=5000)
    if W:
        print(len(W),flush=True)
        path=Path('tmp/layers/pure'+str(lo).replace('/','_')+'-'+str(hi).replace('/','_')+'.dat')
        if path.exists() and len(path.read_text().splitlines())<=len(W)+1:return True
        with path.open('w') as out:
            print(lo,hi,file=out)
            for x in W:print(*sum(x,()),file=out)
        return True
if __name__=='__main__':
    for lo,hi in [(0,1),(0,'1/2'),('1/2',1),(0,'1/3'),('1/3','1/2')]:
        for k in (3,4,5,6,8,10):
            if run(lo,hi,k):break
