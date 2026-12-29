from center import *
from narrow import *
def arithmetic(R,X):
    return tuple(sum(q[j]*c for q,c in zip(R,X))for j in range(9))
def sample(W):
    V=[sum(Fraction(r[j],sum(r))for r in W)for j in range(len(W[0]))]
    return tuple(v/sum(V) for v in V)
def measure(L):
    for i,R,[s],W in L:
        r=arithmetic(R,sample(W))
        (n,b,c),T,U=report([r],s)
        M=max(max(x)for x in U)
        d=next(j for j in range(4)if dot(face(n),face(j))==-1)
        print(i,s, ' '.join(str(round(float(x/M)*100))+','+str(round(float(y/M)*100))for x,y in U), 'n,b,c',n,b,c,'lower', round(float(max(U[d])*3/M),2), 'gap',round(float((2*U[c][1]-U[c][0])/M),2))
if __name__=='__main__':measure(audit21())
