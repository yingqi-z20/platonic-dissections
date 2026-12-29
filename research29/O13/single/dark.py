from sample import *
with open('dark.in','w')as f:
 for j in range(4):
   d=list(records(open(f'v{j}.out')))
   for i,R,S in sorted(d,key=lambda z:-len(z[2]))[:2]+d[:2]:save(i,R,S[:4],f)
