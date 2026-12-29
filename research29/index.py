"""查询本轮补充的实心正多面体全等等分充分条件。未收录不代表不存在。"""
import argparse
import csv
import io
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import lookup as base

# Every path printed by this program is relative to the project root.
ADD = {
    "T8": ("旗分带", base.PROPER, base.IN, "main/T8/README.md"),
    "T16": ("四点星和交替回路", base.PROPER, base.IN, "main/T16/README.md"),
    "D14": ("七点图", base.PROPER, base.FREE, "D14/README.md"),
    "I14": ("小尺度七点图", base.PROPER, base.FREE, "D14/ico/README.md"),
    "D28": ("双旗", base.BOTH, base.FREE, "D14/double28.md"),
    "I28": ("双旗", base.BOTH, base.FREE, "D14/ico/README.md"),
    "I50": ("五点路径换基", base.PROPER, base.FREE, "main/I50/README.md"),
    "D100": ("双旗", base.BOTH, base.FREE, "main/bars/D100.md"),
    "I100": ("五点折杆", base.BOTH, base.FREE, "main/bars/I100.md"),
    "D140": ("七点折杆", base.BOTH, base.FREE, "D14/D140.md"),
}
OPEN = {
    "T5": "T5/README.md", "T11": "T11/README.md", "O13": "O13/README.md",
    "T21": "../unbounded/t21_coupled.md", "T22": "main/vertices/t22.md",
    "D7": "main/DI7/README.md", "I7": "main/DI7/README.md",
    "D9": "main/DI9/README.md", "I9": "main/DI9/README.md",
    "D25": "main/tree25/README.md", "I25": "main/tree25/README.md",
    "D56": "D14/multiples/README.md", "I56": "D14/multiples/README.md",
    "D70": "main/D70/README.md", "I70": "D14/multiples/README.md",
    "I140": "main/bars/I140.md",
}


def construction(p, k):
    key = p + str(k)
    if key in ADD:
        method, orient, conn, path = ADD[key]
        return method, orient, conn, 'research29/' + path
    old = base.baseline_v2(p,k)
    if key in OPEN and not old[1]:
        doc = (HERE / OPEN[key]).resolve().relative_to(ROOT)
        return '', '', '', str(doc)
    # Separate family study in the same workspace. Do not weaken an existing option.
    if p in "DI":
        if k%6==0 and old[1] != base.PROPER:
            return "保向六倍数",base.PROPER,base.FREE,"families29/proper/README.md"
        if not old[1]:
            def dyadic(t):
                return k%t==0 and ((k//t)&(k//t-1))==0
            if dyadic(20):
                return "二进位点列",base.BOTH,base.FREE,f"families29/gold/{p}20.md"
            if p=="D" and dyadic(200):
                return "五进位",base.BOTH,base.FREE,"families29/gold/D五进位.md"
    return old


def line(p, k):
    method, orient, conn, path = construction(p,k)
    if not (ROOT / path).is_file():
        raise FileNotFoundError(path)
    was = base.baseline_v2(p,k)
    tag = "本包未决" if not orient else "补充存在性" if not was[1] else "原表已覆盖"
    return (p+str(k),base.NAMES[p],k,tag,method,orient,conn,path)


def snapshot():
    raw = io.StringIO(newline="")
    w = csv.writer(raw, lineterminator="\n")
    w.writerow(("编号","母体","份数","相对前版","方法","取向","连通性","从项目根目录起的路径"))
    total = old = 0
    for p in base.NAMES:
        before = count = 0
        new = []
        for k in range(1,121):
            z = line(p,k)
            w.writerow(z)
            before += bool(base.baseline_v2(p,k)[1])
            count += bool(z[5])
            if z[3]=="补充存在性":
                new.append(z[0])
        print(base.NAMES[p],before,'→',count,*new)
        total += count
        old += before
    print('合计',old,'→',total,'/ 600')
    return raw.getvalue().encode("utf-8-sig")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("ids", nargs="*")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--check',action='store_true')
    mode.add_argument('--write',action='store_true')
    args = ap.parse_args()
    if args.check or args.write:
        data = snapshot()
        fn = HERE / "份数表.csv"
        if args.write:
            fn.write_bytes(data)
        elif fn.read_bytes()!=data:
            raise SystemExit("份数表与脚本不符")
        for key in ADD.keys() | OPEN.keys():
            line(key[0],int(key[1:]))
    for key in args.ids:
        key = key.upper()
        if not re.fullmatch("[TCODI][1-9][0-9]*",key):
            ap.error("编号应为 T16、D14 等格式")
        print("  ".join(str(v) for v in line(key[0],int(key[1:])) if v))
    if not args.ids and not args.write and not args.check:
        ap.print_help()


if __name__ == '__main__':
    main()
