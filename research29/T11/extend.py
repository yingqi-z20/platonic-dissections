"""Extend an existing state to a larger edge box."""
import sys
from boards import edge

def state(fn):
    st=''.join(open(fn).read().split())
    i=0
    while i<len(st):
        yield st[i]=='.'
        i+=1 if st[i]=='.' else 3

def extend(ij,s,fn,t):
    i,j=map(int,ij)
    old={x:ty for ty,(x,*rest) in zip(state(fn),edge(i,j,s),strict=True)}
    return ''.join('.' if old.get(x,v if v>=0 else init) else '???' for x,v,init,mask,adj in edge(i,j,t))
if __name__=='__main__': print(extend(sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4])))
