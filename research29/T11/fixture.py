from pumpmatch import *
D4={V,(-19,-1,1,19),(-12,-3,-2,17),(-7,2,3,2)}
P4={(-22,-3,8,17),(-21,6,-2,17),(-10,0,1,9),(-10,0,10,0),(-9,9,0,0)}
def sample():
    p=Pattern(4,D4,P4)
    print('initial',len(p.free(0)),len(p.free(1)),flush=True)
    for z in (500,5000,50000):
        for a in p.free(1):
            if p.query(1,a)==None:p.augment(1,a,z)
        print('at',z,len(p.free(0)),len(p.free(1)),flush=True)
        if not p.free(1):break
    print('A',p.free(0),'B',p.free(1),'links',list(map(len,p.links)))
if __name__=='__main__':sample()
