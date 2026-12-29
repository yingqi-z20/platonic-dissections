"""Spatial summaries of unmatched endpoints. A diagnostic only."""
from collections import Counter
from pathlib import Path
import sys

def report(path):
    print(path)
    rows=[tuple(map(int,line.split())) for line in Path(path).read_text().splitlines()]
    for i in (0,1):
        q=[x[2:6] for x in rows if x[0]==i]
        if not q:continue
        n=sum(q[0]);s=sorted([sorted(x) for x in q])
        print('A' if i==0 else 'B',len(q),'nearest face',Counter(pt.index(min(pt)) for pt in q),'nearest vertex',Counter(pt.index(max(pt)) for pt in q))
        print('distance to face, edge, vertex (percentiles 10,25,50,75,90,100)')
        for m in range(1,4):
            t=sorted(sum(x[:m]) for x in s)
            print([t[min(len(t)-1,len(t)*p//100)] for p in [10,25,50,75,90,100]])
        print('most common',Counter((x[0],x[1]//5,x[2]//10) for x in s).most_common(5))
if __name__=='__main__':
    for path in sys.argv[1:]:report(path)
