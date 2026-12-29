"""Extract only the three edge tables needed for a single corner."""
import sys
tag=int(sys.argv[1]);v=tag%10
f=open('tmp/collar.dat')
for _ in range(24):print(next(f),end='')
for l in range(1,tag//10+1):
    print(next(f),end='')
    for i in range(4):
        print(next(f),end='')
        while int(next(f).split()[0])>=0:pass
        print(-1)
    for i in range(4):
        for j in range(i+1,4):
            line=next(f)
            assert [i,j]==list(map(int,line.split()))
            print(line,end='')
            for _ in range(107):
                line=next(f)
                print(line if v not in (i,j) and tag//10==l else '-'*3531+'\n',end='')
