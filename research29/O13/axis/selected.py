from shape import *
def final():
 good=set()
 for s in open('ideal2.log'):
    f=s.split()
    if 'yes' in f or 'timeout'in f:good.add(int(f[1]))
 for k,L in cases().items():
    if k[0] in good:
        j,a=k;U=L[0][1][2]
        yield k,U,L
if __name__=="__main__":
 for (j,a),U,L in final():print(j,a,U,len(L))
