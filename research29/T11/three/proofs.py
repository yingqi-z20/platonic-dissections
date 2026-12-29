"""Generate, or check with the standard library, a list of unit propagation refutations."""
from check import *
from pathlib import Path

def prove(fn,dst,m):
    from pysat.solvers import Solver
    t=time.time()
    failed=[]
    with open(dst,'w') as cert:
        for j,line in enumerate(open(fn)):
            h=sum(fromline(line)[0][0])
            for radius in sorted(set((m,min(11,m+1),11))):
                if radius<m:continue
                C,rules=formula(fromline(line),radius+h,radius)
                with Solver(name='g4',bootstrap_with=rules,with_proof=True) as s:
                    s.conf_budget(8000)
                    res=s.solve_limited()
                    if res is False:
                        proof=[p for p in s.get_proof() if not p.startswith('d')]
                        if not proof or proof[-1].strip()!='0':proof.append('0')
                        print('p',j,radius,file=cert)
                        for p in proof:print(p.strip(),file=cert)
                        if j%10==0:print(j,radius,len(proof),s.accum_stats()['conflicts'],round(time.time()-t,2),flush=True)
                        break
            else:failed.append(j)
    print('unresolved',failed,flush=True)

class RUP:
    def __init__(self,clauses,n):
        self.watched=[[] for _ in range(2*n+1)]
        self.known=set()
        self.empty=False
        for c in clauses:self.add(c)
    def add(self,c):
        if not c:self.empty=True
        elif len(c)==1:
            if -c[0] in self.known:self.empty=True
            self.known.add(c[0])
        else:
            self.watched[c[0]].append(c);self.watched[c[1]].append(c)
    def check(self,row):
        if self.empty:return True
        q=list(self.known)+[-i for i in row];seen=set()
        while q:
            t=q.pop()
            if -t in seen:return True
            if t in seen:continue
            seen.add(t)
            arr=self.watched[-t];i=0
            while i<len(arr):
                c=arr[i]
                if c[1]!=-t:c[0],c[1]=c[1],c[0]
                assert c[1]==-t
                if c[0] in seen:
                    i+=1;continue
                for j in range(2,len(c)):
                    if -c[j] not in seen:
                        c[1],c[j]=c[j],c[1]
                        arr[i]=arr[-1];arr.pop()
                        self.watched[c[1]].append(c)
                        break
                else:
                    if -c[0] in seen:return True
                    q.append(c[0]);i+=1
        return False

def verify(fn,dst,m=11):
    tbl=Path(fn).read_text().splitlines()
    done=0;total=0
    with open(dst) as f:
        for hdr in f:
            p,j,r=hdr.split();j=int(j);r=int(r)
            assert p=='p' and j==done and 0<=r<=m
            table=fromline(tbl[j]);n=r+sum(table[0][0])
            C,F=formula(table,n,r)
            rup=RUP(F,len(C))
            for line in f:
                row=list(map(int,line.split()))
                assert row.pop()==0 and all(0<abs(z)<=len(C) for z in row)
                total+=1
                assert rup.check(row),(fn,j,total,row)
                if not row:break
                rup.add(row)
            else:raise ValueError('missing contradiction')
            done+=1
    assert done==len(tbl)
    print(fn,'configurations',done,'RUP steps',total,'verified',flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('verification requires assertions')
    mode,fn,dst,m=sys.argv[1:]
    if mode=='prove':prove(fn,dst,int(m))
    else:verify(fn,dst,int(m))
