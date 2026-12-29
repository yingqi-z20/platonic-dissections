from classes import *
groups=[info(s)for s in init()]
for name in sys.argv[1:]:
  L=list(records(open(name)))
  Z=Counter(groups[j]for i,R,V in L for j in V)
  print(name,sum(Z.values()),sorted(Z.items(),key=lambda x:-x[-1])[:5])
