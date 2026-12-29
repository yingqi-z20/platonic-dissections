from pilot import *
from verify import parse
for t in ('a','l'):
 L=list(parse(open(t+'2.out')))
 if t=='a':L=refine(L,cut)
 else:L=refine(L,lambda n,r:branch(r,0,1))
 for d,l,m in [(1,100,25),(2,120,61),(3,150,140),(4,175,340)]:
    L=screen(D/'screen',d,l,m)(L)
    write(t+'b'+str(d),L)
    if not L:break
