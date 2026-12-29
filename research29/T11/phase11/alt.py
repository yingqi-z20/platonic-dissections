"""Period eleven with a nonzero displacement compatible with each wall count."""
from all import *
from path import loops,testcone
class Alt(Pattern):
    def __init__(self):
        self.code='alt34'
        self.p=11
        self.s=3
        self.w=(0,1,2,3)
        self.C={0,2,4}
        self.D=[tuple((-10,3,3,4)[i] for i in g) for g in G]
        self.dc=list(map(self.phase,self.D))
        good=[(v,S) for v,S in allmatch(3,4,self.w,self.C) if all(x%11==0 for x in v)]
        assert len(good)==1
        self.net,S=good[0]
        self.chosen=[{S[i,a] for a in range(3)} if i not in self.C else set() for i in range(self.p)]
    def test(self):
        return super().test(expected=(11,-11,-11,11))
if __name__=='__main__':
    t=Alt()
    print(t.net,t.test(),t.chosen,flush=True)
    l=set()
    for i in range(-1,6):
        l|=loops(t,i);print(i,len(l),testcone(l))
        if testcone(l)[1]:break
    if len(sys.argv)>1:
        from wall import patch
        name,axes,L,solver,pref,*ws=sys.argv
        for i in map(int,axes):
            for w in map(int,ws):
                if patch(t,i,w,int(L),solver,int(pref)):break
