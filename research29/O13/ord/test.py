from pathlib import Path
from subprocess import run,PIPE
from io import StringIO
import sys,time
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from line_sat import *
def build(ac,R,d,c):
    s="test "+str(ac)+" 0 1\n"+str(len(R))+" "+" ".join(map(str,sum(R,())))+"\n"
    output=run([str(D/'emit'),str(d),str(c)],input=s,text=True,stdout=PIPE,check=True)
    it=StringIO(output.stdout)
    k,n,*force=map(int,next(it).split())
    rows=[];P=[]
    for line in it:
        z=list(map(int,line.split()))
        rows.append([z[:48],z[48:96],z[96:144],[z[144]]]);P.append(tuple(z[145:]))
    assert k==len(rows)
    return rows,P,(n,[[]]if ac and len(force)!=8 else [[x]for x in force])
if __name__=='__main__':
    d,c,cap=map(int,sys.argv[1:4]);t=time.monotonic()
    for i,(n,a,W,R) in enumerate(parse(sys.stdin)):
        rows,P,form=build(a,R,d,c)
        X=[test(rows,s,'cadical195',cap,form)for s in W]
        print(i,n,len(W),len(rows),X.count(True),X.count(None),round(time.monotonic()-t,2),file=sys.stderr,flush=True)
        V=[s for s,b in zip(W,X)if b is not False]
        if V:printone(n,a,V,R);sys.stdout.flush()
