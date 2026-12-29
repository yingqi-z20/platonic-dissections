from orderedproof import *
if __name__=='__main__':
    f,which=sys.argv[1:3]
    rows=[l for l in open(f) if l.split()[3] in which]
    start=time.time()
    for mode in sys.argv[3:]:
        left=[];stats=Counter()
        for i,l in enumerate(rows):
            a,c=solve(parse(l),mode,5000);stats[a]+=1
            if a!=False:left.append(l)
            if i%100==0:print(mode,i,stats,round(time.time()-start,1),flush=True)
        print('FINAL',mode,len(rows),stats,round(time.time()-start,2),flush=True)
        open(f+'.'+which+mode,'w').writelines(left)
        rows=left
        if not left:break
