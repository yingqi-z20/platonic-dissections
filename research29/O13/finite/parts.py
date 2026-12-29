from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from jobs import parse
def split(start,stop,idx):
    for j in [0,1]:
        npoints=nrows=0
        with open(D/f'e{idx+j}.in','w')as f:
            for name,a,W,R in parse(open(D.parent/'construct'/'common.out')):
                i=int(name[1:])
                if i<start or i>=stop or i%2!=j:continue
                assert all(sum(R[0][k:k+3])%2==0 for k in (0,3,6))
                print(name,a,len(W),1,file=f)
                for w in W:print(*w,file=f)
                print(1,*R[0],file=f)
                npoints+=1;nrows+=len(W)
        print(idx+j,npoints,nrows)
if __name__=='__main__':split(*map(int,sys.argv[1:]))
