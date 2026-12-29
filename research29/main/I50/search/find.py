"""Search individual I50 cap cases. Accept only witnesses that replay."""
import argparse
import resource
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from check_caps import pure, profile, roof, stamps


def stack():
    current,hard=resource.getrlimit(resource.RLIMIT_STACK)
    goal=64*1024*1024
    if current!=resource.RLIM_INFINITY and current<goal:
        resource.setrlimit(resource.RLIMIT_STACK,(min(hard,goal) if hard>=0 else goal,hard))


def solve(args,exe):
    L=args.length
    rank,boxes=profile(L)
    with tempfile.TemporaryFile(mode="w+") as src:
        for group in stamps():
            for t in group:
                print(*(a for v in t for a in v),file=src)
        print(L,args.seed,args.attempts,args.depth,args.threshold,args.budget,
              args.band,args.width,file=src)
        print(*(roof(j) for j in range(L)),file=src)
        print(len(rank),file=src)
        for i,l,j,k in sorted(rank,key=lambda t:(t[1],t[0],t[2],t[3])):
            print(l,i,j,k,*rank[i,l,j,k],file=src)
        for b in args.ids:
            if not 0<=b<len(boxes):
                raise ValueError(f"phase ID {b} out of range")
            print(b,*boxes[b],file=src)
        src.seek(0)
        with subprocess.Popen([exe],stdin=src,stdout=subprocess.PIPE,text=True) as job:
            for b in args.ids:
                index,*values=map(int,job.stdout.readline().split())
                assert index==b
                if not values:
                    print(L,b,"undecided",flush=True)
                    continue
                row=bytes(values)
                pure(rank,boxes[b],L,row)
                print(L,b,"verified,",len(row)-L,"packets",flush=True)
                if args.out:
                    with (args.out/f"{L}_{b}.bin").open('xb') as f:
                        f.write(struct.pack('<II',b,len(row))+row)
            if job.wait():
                raise RuntimeError("search process failed")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("length",type=int,choices=(3,5))
    parser.add_argument("ids",nargs="+",type=int)
    parser.add_argument("--out",type=Path,help="write raw verified records here (must exist)")
    parser.add_argument("--exe",type=Path,help="use a precompiled solve.cpp")
    for name,value in dict(seed=1,attempts=8,budget=32000,threshold=13,
                           depth=4,width=4,band=1).items():
        parser.add_argument("--"+name,type=int,default=value)
    args=parser.parse_args()
    if not 0<=args.seed<=2000:
        parser.error("choose a seed between 0 and 2000")
    stack()
    if args.exe:
        solve(args,args.exe.resolve())
        return
    with tempfile.TemporaryDirectory() as d:
        exe=Path(d)/"solve"
        subprocess.run(["c++","-O3","-std=c++17",HERE/"solve.cpp","-o",exe],check=True)
        solve(args,exe)


if __name__=='__main__':
    main()
