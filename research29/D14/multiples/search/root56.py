from masks import *
def phases():
    d=coords[0]
    s=(one,p,q)
    r=tuple(a-b for a,b in zip(s,d))
    L=orbit(d)
    M=[d,s,r,neg(d),neg(s),neg(r)]
    return M,[L[x]for x in M]
def klist():
 M,A=phases()
 H=A[0]
 X=list(range(15))
 for K in combinations(X,5):
    k=[sum(1<<g[i]for i in K)for g in proj]
    if k[0]!=min(k[h]for h in H):continue
    Q=[(i,j,l)for i,j,l in combinations(sum(A,[]),3)if (k[i]|k[j]|k[l]).bit_count()==15]
    if Q:yield K,k,Q
if __name__=='__main__':
 M,A=phases()
 C=Counter();B=Counter();L=Counter()
 for K,k,Q in klist():
    C[K]+=len(Q)
    for t in Q:
        p=[next(i for i,e in enumerate(A)if x in e)for x in t]
        z=min(tuple(sorted((a*w+u)%6 for a in p))for u in range(6)for w in [-1,1])
        B[z]+=1;L[K,z]+=1
 print(len(C),B,Counter(z for k,z in L))
def sites():
    M,A=phases()
    V=[(zero,)*3]+M
    return [[(g,j) for j,y in enumerate(V) for s,t in zip(M,A)if tuple(a-b for a,b in zip(y,x))==s for g in t]for x in V]
def feasible():
    E=sites()
    print([len(x)for x in E])
    for q1,q2 in combinations(range(7),2):
        if q1>1:continue
        Q={q1,q2}
        needs=[5 if i in Q else 1 for i in range(7)]
        options=[]
        for i in range(7):
            if i in Q:options.append([()]);continue
            from itertools import combinations_with_replacement
            opts=[L for L in combinations_with_replacement(sorted({j for g,j in E[i]}),3)if len(set(L))>=2 and all(L.count(j)<=needs[j]for j in L)]
            options.append(opts)
        U=[]
        for x in product(*options):
            if all(sum(v.count(i)for v in x)==needs[i]for i in range(7)):U.append(x)
        if U:print(Q,len(U),U[:4])
def facts():
 E=sites()
 H={ (i,j):[g for g,w in opts if w==j]for i,opts in enumerate(E)for j in range(7)}
 return H
def twos():
    H=facts()
    for K in combinations(range(15),4):
        k=[sum(1<<g[i]for i in K)for g in proj]
        if k[0]!=min(k[g]for g in H[0,1]):continue
        for a,d in product(H[2,3],H[3,2]):
            for b,c in combinations(H[2,1],2):
                x=k[a]|k[b]|k[c]
                if x.bit_count()!=12:continue
                J=tuple(i for i in range(15)if not ((x>>proj[d][i])&1))
                m=sum(1<<proj[a][i]for i in J)
                for e,f in combinations(H[3,4],2):
                    if (k[d]|k[e]|k[f]|m).bit_count()!=15:continue
                    j=[sum(1<<g[i]for i in J)for g in proj]
                    if (j[b]|j[c]).bit_count()==6 and (j[e]|j[f]).bit_count()==6:
                        yield K,J,k,j,(a,b,c,d,e,f)
def complete():
    H=facts()
    for K,J,k,j,T in twos():
        a,b,c,d,e,f=T
        m1=j[b]|j[c]
        m4=j[e]|j[f]
        for w,y in product(H[5,6],H[6,5]):
            for x in H[6,0]:
                for u,v in combinations(H[5,4],2):
                    if (k[w]|k[u]|k[v]|j[y]).bit_count()!=15:continue
                    m=m4|j[u]|j[v]
                    if m.bit_count()!=12:continue
                    for z in H[6,1]:
                        if (k[y]|k[z]|k[x]|j[w]).bit_count()!=15:continue
                        l=m1|j[z]
                        if l.bit_count()!=9:continue
                        for h in H[0,4]:
                            if (j[h]|m).bit_count()!=15:continue
                            for g,i in combinations(H[0,1],2):
                                if (j[g]|j[i]|l).bit_count()==(k[h]|k[g]|k[i]|j[x]).bit_count()==15:
                                    yield K,J,T,(w,y,x,u,v,z),(g,i,h)
            for u,v in combinations(H[5,4],2):
                if (k[w]|k[u]|k[v]|j[y]).bit_count()!=15:continue
                m=m4|j[u]|j[v]
                if m.bit_count()!=12:continue
                for p0,r in combinations(H[6,1],2):
                    if (k[y]|k[p0]|k[r]|j[w]).bit_count()!=15:continue
                    l=m1|j[p0]|j[r]
                    if l.bit_count()!=12:continue
                    for h,g in product(H[0,4],H[0,1]):
                        if (j[h]|m).bit_count()!=(15) or (j[g]|l).bit_count()!=15:continue
                        for x in H[0,5]:
                            # P5 already receives from P6, so the opposite pair would not form an edge both ways.
                            pass
