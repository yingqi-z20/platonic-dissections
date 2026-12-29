from masks import *
import functools
ALL=(1<<15)-1
d=(zero,q,p)
rays=orbit(d)
@functools.lru_cache(None)
def mg(S):
 return [sum(1<<r[i]for i in S)for r in proj]
def ks():
 H=rays[d]
 for K in combinations(range(15),5):
    k=mg(K)
    if k[0]!=min(k[g]for g in H):continue
    if any(k[g]|k[h]|k[l]==ALL for g,h,l in combinations(H,3)):
        yield K

def pairs(K):
  k=mg(K)
  W={n:[]for n in rays}
  for n,R in rays.items():
    W[n]=[(g,h,i)for g,h,i in combinations(R,3) if k[g]|k[h]|k[i]==ALL]
  for s,T in rays.items():
    if s==d or s==neg(d):continue
    good=[(g,h,i)for g,h in combinations(rays[d],2)for i in T if k[g]|k[h]|k[i]==ALL]
    if good:yield s,good
def table():
 print('K count',len(list(ks())))
 print(Counter(sum(len(v)for w,v in pairs(K))for K in ks()))
def find(K,J,s,B):
 k,j=mg(K),mg(J)
 triples=defaultdict(list)
 for n,R in rays.items():
    for g,h,i in combinations(R,3):
       if k[g]|k[h]|k[i]==ALL and (j[g]|j[h]|j[i]).bit_count()==6:
           triples[j[g]|j[h]|j[i]].append((n,g,h,i))
 if not triples:return
 opts1=defaultdict(list);opts2=defaultdict(list)
 for g in rays[d]:
    for h in rays[s]:
        for i in rays[neg(d)]:
            typ=k[i]^ (j[g]|j[h])
            if typ.bit_count()!=9:continue
            for item in triples.get(ALL^typ,()):
                yieldkey=(g,h,i)
                opts2[yieldkey].append(item)
 if not opts2:return
 for g,h,l in B:
    if j[g]&j[h]:continue
    for w in rays[s]:
        if k[w]&(j[g]|j[h]):continue
        tail2=triples.get(ALL^(k[w]|j[g]|j[h]),())
        if not tail2:continue
        for y in rays[d]:
            if j[w]&j[y]:continue
            for z in rays[neg(d)]:
                tail0=opts2.get((y,w,z))
                if not tail0:continue
                if k[y]&(j[z]|j[l])or j[z]&j[l]:continue
                tail1=triples.get(ALL^(k[y]|j[z]|j[l]),())
                if tail1:
                    yield g,h,l,w,y,z,tail0,tail1,tail2
def go():
 count=Counter()
 for K in ks():
    b=list(pairs(K))
    if not b:continue
    for J in combinations(range(15),2):
        for s,t in b:
            for args in find(K,J,s,t):
                count[K,J]+=len(args[-1])*len(args[-2])*len(args[-3])
 print('best',len(count),count.most_common(15))
if __name__=='__main__':table();go()
def vector(u,v):return tuple(a+b for a,b in zip(u,v))
def diagrams(K,J):
  for s,t in pairs(K):
      for g,h,l,w,y,z,X,Y,W in find(K,J,s,t):
          for (r0,*t0),(r1,*t1),(r2,*t2) in product(X,Y,W):
             sites=[(zero,)*3,neg(d),neg(s),neg(vector(d,s)),neg(r0),neg(vector(d,r1)),neg(vector(s,r2))]
             labels=[[z],[y],[w],[g,h,l],t0,t1,t2]
             if len(set(sites))!=7:continue
             yield sites,labels,(d,s,r0,r1,r2)
def describe():
 for K,J in [((0,2,3,8,9),(13,14)),((0,2,7,8,9),(1,5)),((0,2,8,9,11),(4,12))]:
    C=Counter()
    for U,L,t in diagrams(K,J):
       T=tuple(sorted(set(map(undir,t)),key=key))
       C[T]+=1
    print(K,J,sum(C.values()),len(C),Counter(len(t)for t in C))
    D0=sorted(set(map(undir,D)),key=key)
    print('axes',[(j,tuple(float(v.a+v.b*1.618)for v in t))for j,t in enumerate(D0)])
    print([(tuple(D0.index(v)for v in a),b)for a,b in C.items()][:100])
def localhits(base,K,J):
 k,j=mg(K),mg(J)
 dirs=base+[neg(w) for w in base]
 src=[g for m in dirs for g in rays[m]]
 P3=[t for t in combinations(src,3)if k[t[0]]|k[t[1]]|k[t[2]]==ALL]
 T=Counter()
 for t in P3:
    U=tuple(sorted(dirs.index(act(F[g],d))%3 for g in t))
    T[U]+=1
 print('P',T)
 # Q input 5 distinct h across 3*6 options, each sends one K
 src=[g for m in base for g in rays[m]]
 Q=Counter()
 for g in src:
    W=[i for i in src if not k[g]&j[i]]
    for t in combinations(W,5):
        if k[g]|j[t[0]]|j[t[1]]|j[t[2]]|j[t[3]]|j[t[4]]==ALL:
            Q[base.index(act(F[g],d)),tuple(sorted(base.index(act(F[i],d))for i in t))]+=1
 print('Q',Q)
