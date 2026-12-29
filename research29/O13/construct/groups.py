from vectors import *
def upper(m):
 return right(m,I[m[0]])
def common():
 for A,B,C in full((6,4,3)):
    if len(closure(A+upper(B)+upper(C)))==12: yield A,B,C
def a4():
 for K in groups():
    if len(K)!=12 or len([C for C in groups() if len(C)==3 and set(C)<=set(K)])<=1:continue
    for H in groups():
        if len(H)!=3 or not set(H)<=set(K):continue
        for j in K:
            if j in H:continue
            D=right(H,j)
            if j!=D[0]:continue
            A=tuple(sorted(H+D))
            if len({ev(g,1) for g in A})!=6 or min(left(I[g],A) for g in A)<A:continue
            stab=[g for g in A if left(g,A)==A]
            for B in cosets(4):
                if not set(upper(B))<=set(K) or min(left(g,B)for g in stab)!=B:continue
                for C in cosets(3):
                    if not set(upper(C))<=set(K) or min(left(g,C)for g in stab if left(g,B)==B)!=C:continue
                    if parity(A+B+C).bit_count()!=3:continue
                    yield A,B,C
if __name__=='__main__':
 mode=sys.argv[1];t,n=map(int,sys.argv[2:4])
 V=list(trial(t,n))
 V.sort(key=lambda p:(max(norm(p[1]),norm(p[2]),norm(lin(p[2],p[1],-1))),max(map(abs,sum(p,())))))
 job(mode,common() if mode=='C' else a4(),((p,)for p in V),4)
