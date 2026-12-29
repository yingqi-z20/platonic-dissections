from formula import *
E=[(4,1,70,70),(2,1,36,38),(4,3,74,74)]
def get(name):
    R=[]
    for line in open(name):
        x=list(map(int,line.split()))
        R.append(tuple(zip(x[::2],x[1::2])))
    return R
def movesq():
    for g in G:
        a=g.index(g[0]^2)-1;b=3+2*g.index(1)+parity(g)
        d=tuple(((-12,-4),(4,0),(4,0),(4,4))[i] for i in g)
        yield a,b,d,(g.index(0),g.index(3),g.index(1),g.index(2))
def profile(U):
    Y={y for x in U for a,b,d in moves() if not forbid(y:=shift(x,d,1),E,1)}
    Ys=sorted(Y)
    def expand(x):
        w=min(a for a,b in x)
        i=[j for j,(a,b) in enumerate(x) if a==w][0]
        h=''.join(str(j)*((b+2)//4) for j,(a,b) in enumerate(x))
        return str(i)+'.'+h
    print('Y',len(Y))
    for l,y in enumerate(Ys):print(l+1,expand(y),y)
    by=defaultdict(list)
    for k,y in enumerate(Ys):
        for a,b,d,g in movesq():
            x=shift(y,d,-1)
            if not forbid(x,E,0):
                by[x,a].append((k+1,b,g))
    for (x,a),h in by.items():
        if len(h)>1 and x not in U and len({expand(Ys[t[0]-1])[0] for t in h})>1:print('overlap',x,a,h)
    return Ys,by
if __name__=='__main__':profile(get('tmp/small0.txt'))
