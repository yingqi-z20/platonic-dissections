"""A rule used by the original bulk: all three slots at each source use the same debit index."""
from negrun import *
class Pure(Test):
    def formula(self,P):
        P=sorted(set(P));assert all(self.valid(x) for x in P)
        def ok(x,z):return not any(self.lt(u,z) for u in x)
        Y={x for x in P if ok(x,self.s)}
        for x in P:
            for d,a,b,g in self.moves:
                y=self.shift(x,d,1)
                if ok(y,self.s):Y.add(y)
        B={x:i+1 for i,x in enumerate(sorted(Y))}
        top=len(B);A=defaultdict(list);F=defaultdict(dict);cls=[]
        def mutex(row):
            for a,b in combinations(row,2):cls.append([-a,-b])
        for y,j in B.items():
            rows=[[-j] for b in range(8)]
            for d,a,b,g in self.moves:
                x=self.shift(y,d,-1)
                if not ok(x,(0,0)):continue
                if g[0] not in F[x]:
                    top+=1;F[x][g[0]]=top
                top+=1;A[x,a].append(top);rows[b].append(top)
                cls.append([-top,F[x][g[0]]])
                if x in B:cls.append([-top,-B[x]])
            for row in rows:cls.append(row);mutex(row)
        for row in A.values():mutex(row)
        for row in F.values():mutex(row.values())
        for x in P:
            for a in range(3):cls.append(A[x,a]+([B[x]] if x in B else []))
        return top,cls,len(B)
if __name__=='__main__':
    for s,l in [(2,1),(3,1),(3,2),(4,1),(5,2),(5,4),(6,1)]:
        t=Pure(Fraction(l,s),Fraction(l,s))
        for n in [s,3*s,5*s,7*s]:
            P=[((i,i),(j,j),(k,k)) for i in range(n+1) for j in range(n+1-i) for k in range(n+1-i-j)]
            W=shrink(t,P,budget=2000)
            if W:
                print('found',s,l,len(W),tuple(tuple(v[0] for v in q)for q in W[:24]),flush=True)
                break
