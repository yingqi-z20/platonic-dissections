from negrun import *
def run(s,lo,hi):
    t=Test(Fraction(1,s),Fraction(1,s),lo,hi)
    for n in (10*s,14*s,lo-1):
        P=[((x,x),(y,y),(z,z)) for x in range(n+1) for y in range(n+1-x) for z in range(n+1-x-y) if min(x,y,z)<s or (hi is not None and x+y+z>=hi-s)]
        W=shrink(t,P,budget=20000)
        if W:
            print('got',s,lo,hi,len(W),flush=True)
            with open('tmp/layers/negUnit%d_%d.dat'%(s,lo),'w') as out:
                print(t.lo,t.hi,lo,hi if hi else '',file=out)
                for x in W:print(*sum(x,()),file=out)
            break
if __name__=='__main__':
    run(3,55,55)
    run(3,66,66)
    run(3,69,None)
