from branch56 import *
def alt(K,J,s,B,a,b):
 k,j=mg(K),mg(J)
 triples=defaultdict(list)
 for n,R in rays.items():
    for g,h,i in combinations(R,3):
       if k[g]|k[h]|k[i]==ALL and (j[g]|j[h]|j[i]).bit_count()==6:
           triples[j[g]|j[h]|j[i]].append((n,g,h,i))
 if not triples:return
 opts1=defaultdict(list);opts2=defaultdict(list)
 for g in rays[a]:
    for h in rays[b]:
        for i in rays[neg(a)]:
            typ=k[i]^ (j[g]|j[h])
            if typ.bit_count()!=9:continue
            for item in triples.get(ALL^typ,()):
                yieldkey=(g,h,i)
                opts2[yieldkey].append(item)
 if not opts2:return
 for g,h,l in B:
    if j[g]&j[h]:continue
    for w in rays[b]:
        if k[w]&(j[g]|j[h]):continue
        tail2=triples.get(ALL^(k[w]|j[g]|j[h]),())
        if not tail2:continue
        for y in rays[a]:
            if j[w]&j[y]:continue
            for z in rays[neg(a)]:
                tail0=opts2.get((y,w,z))
                if not tail0:continue
                if k[y]&(j[z]|j[l])or j[z]&j[l]:continue
                tail1=triples.get(ALL^(k[y]|j[z]|j[l]),())
                if tail1:
                    yield g,h,l,w,y,z,tail0,tail1,tail2
D0=sorted(set(map(undir,D)),key=key)
def full_shapes(K,J):
 for s,t in pairs(K):
    for a,b in product(D,repeat=2):
       o=vector(a,s)
       if o!=vector(b,d)or o==(zero,)*3:continue
       if a==d:continue
       for g,h,l,w,y,z,X,Y,W in alt(K,J,s,t,a,b):
          for (r0,*t0),(r1,*t1),(r2,*t2) in product(X,Y,W):
             sites=[o,s,d,(zero,)*3,vector(o,neg(r0)),vector(s,neg(r1)),vector(d,neg(r2))]
             labels=[[z],[y],[w],[g,h,l],t0,t1,t2]
             if len(set(sites))!=7:continue
             yield sites,labels,(d,s,a,b,r0,r1,r2)
def go2():
 count=Counter()
 for K in ks():
    b=list(pairs(K))
    if not b:continue
    for J in combinations(range(15),2):
        for U,L,t in full_shapes(K,J):
            W=tuple(sorted(set(D0.index(undir(v))for v in t)))
            count[K,J,W]+=1
 print('total',len(count),sum(count.values()),Counter(len(W)for K,J,W in count))
 print(count.most_common(10))
if __name__=='__main__':go2()
