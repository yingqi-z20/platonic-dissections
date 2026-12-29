import verify as v
from model import solve
import time
t=time.monotonic()
for n,W,R in v.parse(open('restart.in').read()):
 if n!='L2_0':continue
 w=(35219269222657,26388279066690,17448304642)
 assert w in W
 for d,c in [(6,245),(6,275),(6,260),(7,194),(7,206),(6,240)]:
    rows,M,P=v.build(R,d,c)
    b=solve(rows,M,w,30000,'glucose4')
    print(d,c,len(rows),b,round(time.monotonic()-t,2),flush=True)
    if b is False:break
