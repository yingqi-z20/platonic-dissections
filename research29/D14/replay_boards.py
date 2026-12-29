"""Direct assembly tests for finite, truncated D14 boards.
The test retains the exact top offset in the proof and manually creates
holes on long arms, with the correct total residue, to stress the joins.
This is a regression test, not the universal argument.
"""
from collections import Counter
from random import Random
import sys, json, zlib
from check_d14 import (N,L,Z,p,a,one,GOLD,read,check_library,corner,
                       cycle,reverse,empty,weight)

def load_old(path):
    return json.loads(zlib.decompress(path.read_bytes()))

def rot(t,j=1):
    r=j%3
    return t[r:]+t[:r]

class Book:
    def __init__(self):
        self.lib=check_library()
        self.old=load_old(GOLD/'small/local14.z')
        self.bars=load_old(GOLD/'fourteen/pillar.z')
        self.ids={}
        self.tables={}
        for g in ('cap','center','start','slab','arms'):
            table=self.tables[g]=read(g)
            ids=self.ids[g]={}
            for k,(shift,out,rows)in table.items():
                i,inc=k.split()
                if inc!=empty:continue
                V={(x+u,y+v,z+w) for idx,x,y,z in rows for u,v,w in self.lib[idx]}
                S=reverse(V,inc,out)
                # Cap keys already incorporate the actual rotation chosen.
                assert not shift or g=='cap'
                ids[S]=i
        self.decoded={}

    def get(self,g,S,inc):
        i=self.ids[g][frozenset(S)]
        shift,out,rows=self.tables[g][i+' '+inc]
        return rows,out

    def sites(self,rows):
        k=id(rows)
        if k not in self.decoded:
            self.decoded[k]=tuple((x+u,y+v,z+w) for idx,x,y,z in rows for u,v,w in self.lib[idx])
        return self.decoded[k]

class Replay:
    def __init__(self,book,h,xi,d=1009):
        assert h%2==0 and 10<=h<=100 and len(set(xi))==3 and all(0<v<d for v in xi)
        self.book,self.h,self.d=book,h,d
        self.T=[(p*Z(N)-(a+Z(2))*Z(L-h))*Z(d)-Z(sum(xi))-(a-one)*Z(v) for v in xi]
        self.correction={}
        self.used=set()
        self.stats=Counter()
        # Direct enumeration of all integral triples of this truncated board.
        # Bound x,y by the corresponding single-variable inequalities.
        axis=[next(k for k in range(4*h+30)if (a*Z(k*d)-T).sign()>=0)for T in self.T]
        V=set()
        for x in range(axis[0]):
            for y in range(axis[1]):
                # Find the first failing z under each of the three inequalities.
                u=self.T[0]-a*Z(d*x)-Z(d*y)
                v=self.T[1]-a*Z(d*y)-Z(d*x)
                w=self.T[2]-Z(d*(x+y))
                height=min(self.ceil(u),self.ceil(v),self.ceil(w,True))
                V.update((x,y,z)for z in range(height))
        self.V=V

    def ceil(self,t,slant=False):
        key=(t,slant)
        if key not in self.correction:
            lo,hi=-5*self.h-50,5*self.h+50
            step=(a if slant else one)*Z(self.d)
            while lo<hi:
                m=(lo+hi)//2
                if (step*Z(m)-t).sign()<0:lo=m+1
                else:hi=m
            self.correction[key]=lo
        return self.correction[key]

    def use(self,rows,offset,axes):
        X,Y,Z0=axes
        offx,offy,offz=offset
        # Store points in the original axis order (axes is cyclic).
        assert axes==rot((0,1,2),X)
        for x,y,z in self.book.sites(rows):
            v=rot((x+offx,y+offy,z+offz),-X)
            assert v in self.V and v not in self.holes and v not in self.used,v
            self.used.add(v)

    def arm(self,raw,axis,t,H):
        # Coordinates are rotated so the arm runs along the first coordinate.
        A=[rot(v,axis)for v in raw]
        heights=tuple(sum(1 for x,y,z in A if (y,z)==(u,v))for u,v in ((0,0),(1,0),(0,1),(1,1)))
        h=heights[0]
        case={(0,0,0):0,(0,0,1):1,(1,1,1):4}[tuple(h-e for e in heights[1:])]
        n,cap=self.book.old[f'cap {case}']
        b=(t,t,0)
        def attach(rows,pos):
            base=rot(tuple(x+y for x,y in zip(self.base,b)),axis)
            self.use(rows,(base[0]+pos,base[1],base[2]),rot(self.axes,axis))
        attach(cap,h-n)
        m=h-n
        self.stats[f'cap{case}']+=1
        if H:
            assert len(H)==1
            w,y,z=rot(next(iter(H)),axis)
            u=next(s for s in range(w-8,w+1)if (m-s-9)%7==0)
            assert u>=4 and u+9<=m
            attach(self.book.bars[f'hole {w-u} {y} {z}'],u)
            self.stats['holes']+=1
            for j in range(u+9,m,7):attach(self.book.bars['rod'],j)
            m=u
        minlen=6 if t==0 else 4
        assert m>=minlen
        n=minlen+(m-minlen)%7
        for s in range(n,m,7):attach(self.book.bars['rod'],s)
        return n

    def slab(self,S,H,inc):
        def apply(rows,t=0):
            self.use(rows,(self.base[0]+t,self.base[1]+t,self.base[2]),self.axes)
        X,Y,_=self.axes
        A,B=[self.T[i]-Z(sum(self.base)*self.d)-(a-one)*Z(self.base[j]*self.d)for j,i in enumerate((X,Y))]
        def above(v):return all((x-v*Z(self.d)).sign()>0 for x in (A,B))
        if not above(a*Z(12)):
            g='slab' if all((u*Z(4)-Z(65*self.d)).sign()>0 for u in (A,B))else 'start'
            self.stats[g]+=1
            assert not H
            rows,out=self.book.get(g,S,inc)
            apply(rows)
            return out
        self.stats['long']+=1
        t=2
        while above(a*Z(10)+(a+one)*Z(t)):t+=2
        C={(x-t,y-t,z)for x,y,z in S if x>=t and y>=t}
        residue=len(C)%7
        rows,zero=self.book.get('center',C-corner(residue),empty)
        assert zero==empty
        apply(rows,t)
        for t in range(t-2,-1,-2):
            lengths=[]
            for j in (0,1):
                xarm={(x-t,y-t,z)for x,y,z in S if x>=t and y>=t and (x if j else y)<t+2}
                holes={(x-t,y-t,z)for x,y,z in H if (x-t,y-t,z)in xarm}
                lengths.append(self.arm(xarm,j,t,holes))
            u,v=lengths
            if t:
                apply(self.book.old[f'L {u} {v} {residue}'],t)
                residue=(4*(u+v-2)+residue)%7
                self.stats['middle']+=1
            else:
                U={(x,y,z)for x in range(u)for y in range(v)for z in range(2)if min(x,y)<2}
                U.update((x+2,y+2,z)for x,y,z in corner(residue))
                rows,out=self.book.get('arms',U,inc)
                apply(rows)
                return out

    def run(self,seed):
        h=self.h
        C={(x-h,y-h,z-h)for x,y,z in self.V if min(x,y,z)>=h}
        axes=(0,1,2)
        for j in range(3):
            if frozenset(C)in self.book.ids['cap']:break
            C=cycle(C)
            axes=rot(axes)
        rows,inc=self.book.get('cap',C,empty)
        n=len(self.V)%7+(7 if h>=32 else 0)
        # For each selected slab place one hole on one of the two inner arms.
        # Different slabs are disjoint. This only tests the grid assembly.
        steps=3*h//2
        b=[h]*3
        order=axes
        self.holes=set()
        layers=[set()for _ in range(steps)]
        self.stats['top_axis'+str(axes[0])]+=1
        for v in self.V:
            k=max(3*((h-v[ax]-1)//2)+pos for pos,ax in enumerate(axes))
            if k>=0:layers[k].add(v)
        assert len(C)+sum(map(len,layers))==len(self.V)
        for k in range(steps):
            b[order[0]]-=2
            order=rot(order)
            if k>=steps-n:
                j=(k+seed)%2
                t=2+2*((k+seed)%2)
                big=16+((k+seed)%4)
                s=(k//2)%2
                local=(t+s,t+big,k%2)if j else(t+big,t+s,k%2)
                point=tuple(a+b0 for a,b0 in zip(rot(local,-order[0]),b))
                assert point in layers[k]
                self.holes.add(point)
        assert len(self.holes)==n
        self.use(rows,(h,h,h),axes)
        count=len(C)
        b=[h]*3
        for V in layers:
            b[axes[0]]-=2
            axes=rot(axes)
            self.base=rot(tuple(b),axes[0])
            self.axes=axes
            def localize(B):
                return {rot((x-b[0],y-b[1],z-b[2]),axes[0])for x,y,z in B}
            S,H=localize(V),localize(V&self.holes)
            self.stats['in '+inc]+=1
            inc=self.slab(S,H,inc)
            count+=len(V)-len(H)
            assert (count-weight(inc))%7==0
        assert not sum(b) and inc==empty
        assert self.used==self.V-self.holes
        self.stats['sites']+=len(self.used)
        self.stats['boards']+=1
        self.stats['layers']+=steps
        return self.stats

def main():
    if not __debug__:raise SystemExit('Enable assertions.')
    rng=Random(12963)
    book=Book()
    n=int(sys.argv[1])if len(sys.argv)>1 else 12
    total=Counter()
    for i in range(n):
        h=(20,24,32,34)[i%4]
        xi=rng.sample(range(1,1009),3)
        board=Replay(book,h,xi)
        stats=board.run(i)
        print(i,h,xi,len(board.V),stats['holes'],stats['sites'],flush=True)
        total.update(stats)
    print(dict(sorted(total.items())))
if __name__=='__main__':main()
