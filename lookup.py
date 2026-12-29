"""Look up *sufficient* constructions in this research snapshot. No negative inference."""
import argparse
import csv
from io import StringIO
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
NAMES = dict(T="正四面体", C="正方体", O="正八面体", D="正十二面体", I="正二十面体")
ORDERS = dict(T=24, C=48, O=48, D=120, I=120)
SPECIAL = {
    "T5":"orientation.md", "T11":"unbounded/t11_wall.md", "T13":"unbounded/two_shifts.md",
    "T21":"unbounded/t21_coupled.md", "O13":"octa5/续研索引.md",
    "D14":"golden/small/d14_breakpoint.md", "I50":"问题清单.md",
    "I9":"问题清单.md", "D25":"问题清单.md", "I25":"问题清单.md",
}
IN = "内部路径连通"
PATH = "闭集路径连通"
EDGE = "删去一维零测集仍路径连通"
FREE = "未要求连通"
PROPER = "保向"
BOTH = "允许反向"


def baseline_v2(p, k):
    """One option, not an optimality statement. The order and connectivity hold together."""
    if p == "C":
        return "平行分层", PROPER, IN, "README.md"
    if p in ("T","O"):
        if k % 6 == 0:
            return "六倍数", PROPER, IN, "general/connected-6k.md"
        if p == "O" and k % 4 == 0:
            return "四倍数", PROPER, IN, "general/connected-4k-O.md"
        if k in (9,15) or p == "O" and k in (10,14,27):
            return "分带", PROPER, IN, "connected/O27.md" if k == 27 else "connected/README.md"
        if p == "T":
            if k == 7:
                return "三套原型", BOTH, EDGE, "tetra7/README.md"
            if k in (10,14):
                return "整数胞分带", BOTH, EDGE, "certificates/README.md"
            if k % 4 == 0 and k not in (4,8):
                if k in (40,56):
                    return "八倍数", BOTH, FREE, "unbounded/even.md"
                if k % 8 == 4:
                    return "四倍奇数", BOTH, IN, "unbounded/connected_odd.md"
                if k == 16:
                    return "三套旗铺法", BOTH, IN, "connected/T16.md"
                assert k in (32,64) or k >= 80
                return "交叉格子", BOTH, IN, "connected/grid.md"
        else:
            if k == 5:
                return "六套原型", PROPER, IN, "five/README.md"
            if k in (7,21,51):
                return "八面体奇数份", BOTH, PATH if k != 51 else FREE, "octa5/README.md"
            if k == 11:
                return "三张位表", PROPER, PATH, "eleven/README.md"
            if k == 22:
                return "正旗与中心反演", BOTH, PATH, "eleven/double.md"
    else:
        if k in (18,50) and (k == 18 or p == "D"):
            return "保向模板", PROPER, FREE, f"smallgold/{p}{k}.md"
        if k == 14 and p == "I":
            return "七点图", PROPER, FREE, "golden/i14.md"
        if k == 80:
            return "保向实铺", PROPER, FREE, "golden/proper.md"
        if k in (16,32,160):
            path = {16:"README", 32:p.lower()+"32", 160:"star160"}[k]
            return "黄金坐标", BOTH, FREE, f"golden/{path}.md"
        if 60 % k == 0:
            return "旋转群", PROPER, IN if k in (1,2,3,4,5,6,10,12,60) else FREE, "README.md"
        if k % 15 == 0:
            return "十五倍数", PROPER, FREE, "golden/fifteen.md"
        if k % 6 == 0:
            return "六倍数", BOTH, FREE, f"smallgold/{p}6.md"
    if ORDERS[p] % k == 0:
        if p in ("T","O"):
            assert k in (1,2,3,4,8)
            return "对称子群", BOTH if k == 8 else PROPER, IN, "README.md"
        return "全对称群", BOTH, FREE, "README.md"
    return "", "", "", SPECIAL.get(p+str(k), "问题清单.md")


def construction(p, k):
    from research29.index import construction as latest
    return latest(p, k)


def entry(p, k):
    assert k >= 1 and p in NAMES
    method, orient, conn, path = construction(p,k)
    assert (ROOT / path).is_file(), path
    classic = p == "C" or ORDERS[p] % k == 0
    assert not classic or orient
    return (p+str(k), NAMES[p], k, "基准已覆盖" if classic else "有构造稿" if orient else "本包未决",
            method, orient, conn, path)


def table(limit=120):
    f = StringIO(newline="")
    out = csv.writer(f, lineterminator="\n")
    out.writerow(("编号","母体","份数","一般存在性","所选方法","该构造取向","该构造连通性","相对路径"))
    for p in NAMES:
        count = extra = 0
        missing = []
        for k in range(1,limit+1):
            row = entry(p,k)
            out.writerow(row)
            if row[5]:
                count += 1
                extra += row[3] == "有构造稿"
            else:
                missing.append(k)
        print(NAMES[p], count, f"/ {limit}，基准外 {extra}，未覆盖前十项", missing[:10])
    return f.getvalue().encode("utf-8-sig")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("ids", nargs="*", help="Examples T5 D14 I14 O27")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="Regenerate the snapshot CSV")
    mode.add_argument("--check", action="store_true", help="Compare the snapshot CSV")
    args = ap.parse_args()
    if args.write or args.check:
        data = table()
        fn = ROOT / "份数表.csv"
        if args.write:
            fn.write_bytes(data)
        elif data != fn.read_bytes():
            raise SystemExit("CSV mismatch")
        else:
            print("PASS 600 rows")
    for key in args.ids:
        key = key.upper()
        if not re.fullmatch("[TCODI][1-9][0-9]*", key):
            ap.error(f"Invalid key {key}")
        print("  ".join(str(x) for x in entry(key[0],int(key[1:])) if x))
    if not args.ids and not args.write and not args.check:
        ap.print_help()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
