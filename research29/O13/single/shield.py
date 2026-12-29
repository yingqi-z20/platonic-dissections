from audit22 import *
from narrow import reducepair
def build(tmp):
    s=(D/'middle.hpp').read_text()
    s=once(s,'const vector<int>&incoming):Signs','const vector<int>&incoming,int option):Signs')
    s=once(s,'      vector<F> pts{{}};', (D/'shield.inc').read_text()+'      vector<F> pts{{}};')
    (tmp/'shield.hpp').write_text(s)
    s=once((D/'middle.cpp').read_text(),'middle.hpp','shield.hpp')
    s=once(s,'Bucket b(p,d,cut,limit,k,base.first,ids,caps,S,input);','assert(input.size()==1&&input[0]==7825); Bucket b(p,d,cut,limit,k,base.first,ids,caps,S,input,atoi(argv[9]));')
    (tmp/'shield.cpp').write_text(s)
def tables():
    from center import info,rev
    A,B,C,H,n,b,c=info(7825)
    assert (n,b,c)==(2,1,2)
    assert {rev(0,h)for h in B}=={3}
    assert {rev(1,h)for h in B}=={0,2}
    assert 1 in {rev(0,h)for h in H}
    assert 7 in H
def sequence():
    tables()
    for i,R,S,W in audit22():
        X,Z=reducepair(R,W,cap=27)
        yield i,X,S
if __name__=='__main__':
    build(D)
    print(write(list(sequence()),'i23_',4))
