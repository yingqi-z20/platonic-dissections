from faces import *
def expand(i,j,a,b,step):
    t,H=faces(85,'r34','phase11/cert')
    pre=lambda w:'tmp/layers/t34_%d%d_%d'%(i,j,w)
    old=Edge(t,H,i,j,a);new=Edge(t,H,i,j,b)
    text=''.join(Path(pre(a)+'.'+step).read_text().split())
    L=[];p=0
    for _ in range(old.cells):
        r=text[p]=='.';L.append(r);p+=1 if r else 3
    assert p==len(text)
    with open(pre(b)+'.start','w') as out:
        for h,r,c in new.places(0):
            if max(h,r)<a:v=L[old.pos(h,r,c)]
            elif h>=a:v=H[j].isB(r,c)
            else:v=H[i].isB(h,c)
            out.write('.' if v else '???')
    new.write(0)
if __name__=='__main__':expand(*map(int,sys.argv[1:5]),sys.argv[5])
