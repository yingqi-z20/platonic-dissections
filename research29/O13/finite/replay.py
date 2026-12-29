from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'ord'))
from grid import grid,test,parse
sys.path.insert(0,str(D.parent/'construct'))
from rational import local
def main():
    for name,a,W,R in parse(open(D/'e6.out')):
        r=R[0];assert not any(sum(r[k:k+3])%2 for k in (0,3,6))
        for c in [0,1]:
            rows,f=grid(r,a,12,c)
            results=[test(rows,s,'cadical195',9000,f)for s in W]
            print(name,'apex',c,len(rows),results,flush=True)
        for N,d in [(13,26),(26,18),(26,25)]:
            rows=local(r,d,N)
            for b in ('cadical195','glucose4'):
                print(name,'N',N,'d',d,len(rows),b,[test(rows,s,b,30000)for s in W],flush=True)
if __name__=='__main__':main()
