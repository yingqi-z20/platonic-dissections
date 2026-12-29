"""Collect verified counts of obligatory type changes, layer by layer."""
import sys

def summarize(path):
    vacancies = []
    stars = []
    for line in open(path):
        t = line.split()
        if t[:1] == ['vacant']:
            assert t[5] == 'layer' and 10*int(t[6])+int(t[8]) == 10+10*(len(vacancies)//4)+len(vacancies)%4
            x,y,k = map(int, (t[1],t[2],t[4]))
            assert y-x == 11*k and 8*x+3*y == int(t[16])
            vacancies.append([x,y,k])
        if t[1:2] == ['isolated']:
            assert int(t[0]) == 10+10*(len(stars)//4)+len(stars)%4
            stars.append([int(t[-2]),int(t[-1])])
    assert len(vacancies) == len(stars) == 12
    print('layer Aholes Bholes k d_A d_B lower_bound')
    total = 0
    for l in range(3):
        a,b,k = map(sum,zip(*vacancies[4*l:4*l+4]))
        p,q = map(sum,zip(*stars[4*l:4*l+4]))
        f = max(2*p+k,2*q-k)
        print(l+1,a,b,k,p,q,f)
        total += f
    print('sum lower bound',total)
if __name__ == '__main__':
    if not __debug__: raise RuntimeError('keep assertions on')
    summarize(sys.argv[1] if len(sys.argv)>1 else 'border/check.log')
