from inspectrows import *
cnt=Counter()
for line in leftover():
    a,q,A,B,C,u,w,ms,D=labels(line)
    if max(w)>1:continue
    l=u.index(max(u))
    mtype=lambda M:''.join(map(str,sorted(sum([[1] if M[i]==i else [] for i in range(4)],[]))))
    K=tuple(sorted(sum(M[i]==i for i in range(4)) for M in ms))
    if l==a:
        cnt[shape(u),'a',u[q],u[D[a]],K]+=1
    elif l==q:
        cnt[shape(u),'q',u[a],0,()]+=1
    else:
        cnt[shape(u),'d',u[a],0,()]+=1
for k,v in sorted(cnt.items()):print(*k,v)
