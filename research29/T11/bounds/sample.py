from search import *
if __name__=='__main__':
    k=int(sys.argv[1])
    for z in sys.argv[2:]:
        t=Q(z)
        n=17+2*t
        for r in range(2,-2,-1):
            terms=sorted(set(4*i+(r-4*j)*t for j in range(-k-1,k+2) for i in range(-k,2*k+9) if n<4*i+(r-4*j)*t and 4*i+(r-4*j)*t<n+2))
            if not terms:continue
            hi=terms[0]
            base=lcm(n.denominator,t.denominator,hi.denominator)
            print('try',t,n,hi,flush=True)
            ds=[(base,int(t*base),int(n*base),int(hi*base))]*2
            dual(ds,k,r,f'tmp/sample{k}-{t.numerator}_{t.denominator}-{r}.txt',limit=12,tryprimal=True)
