from edge import *
def state(f,n):
    text=''.join(Path(f).read_text().split());u=0;out=[]
    for _ in range(n):
        b=text[u]=='.'
        u+=1 if b else 3;out.append(b)
    assert u==len(text)
    return out
def extend(i,j,u,a,b,s='best'):
    t,H=walls(tag='r')
    pre=lambda w:'tmp/layers/e%d%d_%d_%d'%(i,j,u,w)
    old=Edge(t,H,i,j,a);new=Edge(t,H,i,j,b)
    v=state(pre(a)+'.'+s,old.cells)
    with open(pre(b)+'.start','w') as out:
        for h,r,c in new.places(u):
            if max(h,r)<a:x=v[old.pos(h,r,c)]
            elif h>=a:x=H[j].isB(r,c)
            else:x=H[i].isB(h,c)
            out.write('.' if x else '???')
    new.write(u)
if __name__=='__main__':extend(*map(int,sys.argv[1:6]),*sys.argv[6:])
