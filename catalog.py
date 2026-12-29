"""Build the public index from the verified tables and the stated family theorems."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
NAMES = {"T": "正四面体", "C": "正方体", "O": "正八面体", "D": "正十二面体", "I": "正二十面体"}
TOPOLOGY = ["未要求连通", "闭集路径连通", "删去一维零测集仍路径连通", "内部路径连通"]


def collect():
    entries = {}

    def add(key, topo, proper, proof, data, kind):
        row = dict(topology=topo, proper=proper, proof=proof, data=data, kind=kind)
        entries.setdefault(key, []).append(row)

    edges = set("O14 O15 O18 O20 O28 O30 O32 O40 O60 O64 O9 O96 "
                "T10 T14 T15 T16 T20 T32 T48 T9".split())
    # The level here is the conclusion AFTER applying the indicated construction.
    for folder in ["certificates", "connected/proofs", "connected/doubled", "connected/candidates"]:
        for path in sorted((ROOT / folder).glob("*.json")):
            table = json.loads(path.read_text())
            key = table["poly"] + str(table["k"])
            assert key == path.stem.split("_")[0]
            signs = []
            for s, p, _ in table["maps"]:
                inv = sum(y > x for i, x in enumerate(p) for y in p[:i])
                signs.append(s * (-1) ** inv)
            proper = len(set(signs)) == 1
            if folder == "certificates":
                level, proof, kind = 2 if key in edges else 1, "certificates/README.md", "整数胞分带"
            else:
                proof = "connected/README.md"
                level, kind = {"proofs": (3, "保向分带"), "doubled": (0, "翻倍"),
                               "candidates": (0, "基础原型")}[path.parent.name]
            add(key, level, proper, proof, path.relative_to(ROOT).as_posix(), kind)

    add("T16", 3, False, "connected/T16.md", "connected/mixed/T16.json", "三套旗铺法")
    add("O27", 3, True, "connected/O27.md", "connected/O27.json", "九套分星与分带")
    add("O27", 0, True, "octa5/正八面体二十七等分.md", "octa5/octa27.json", "分星")
    add("O51", 0, False, "octa5/正八面体五十一等分.md", "octa5/octa51.json", "分星")
    add("T7", 2, False, "tetra7/README.md", "tetra7/t7.hex", "三套原型分带")
    add("O5", 3, True, "five/README.md", "five/seed5.z", "六套原型分带")
    add("O11", 1, True, "eleven/README.md", "eleven/sets.z", "三张位表")
    add("O22", 1, False, "eleven/double.md", "eleven/sets.z", "正旗与中心反演")
    add("T18", 0, True, "unbounded/bounds.md", "unbounded/k3.json", "三连杆")
    for k, zh, data in [(5, "五", "5connected"), (7, "七", "7short"), (9, "九", "9"),
                        (11, "十一", "11"), (15, "十五", "15star"), (21, "二十一", "21")]:
        add(f"O{k}", int(k in [5, 7, 21]), k in [5, 11], f"octa5/正八面体{zh}等分.md",
            f"octa5/octa{data}.json", "奇数构造")
    for key in ("T16", "T48", "O32", "O96"):
        add(key, 0, False, "certificates/4454aa/README.md",
            f"certificates/4454aa/{key}.json", "4454aa 的小型证书")
    add("T8", 3, True, "research29/main/T8/README.md", "research29/main/T8/coordinates.json", "保向坐标")
    add("T16", 3, True, "research29/main/T16/connected.md", "research29/main/T16/数据.md", "五套匹配表")
    for k in (14, 28):
        add(f"I{k}", 0, k == 14, "research29/D14/ico/README.md", f"research29/D14/ico/I{k}.json.z", "黄金比坐标")
    for k in (8, 24, 28, 36, 48, 60, 72):
        add(f"T{k}", 0, k in (8, 24, 36), "research29/main/vertices/even.md",
            f"research29/main/vertices/examples/T{k}.json", "顶点平移")
    return {k: sorted(entries[k], key=lambda x: (x["topology"], x["proper"]), reverse=True)
            for k in sorted(entries, key=lambda k: ("TOI".index(k[0]), int(k[1:])))}


def build():
    entries = collect()
    assert len(entries) == 48 and sum(k.startswith("T") for k in entries) == 19
    levels = [sum(v[0]["topology"] == n for v in entries.values()) for n in range(4)]
    total = sum(map(len, entries.values()))
    assert total == 98 and levels == [12, 5, 8, 23]
    assert sum(v[0]["topology"] == 3 and v[0]["proper"] for v in entries.values()) == 23
    lines = ["# 可完整重建的 48 种等分", "",
             f"索引列出 {total} 条构造记录。按每行选用的有限构造分类，{levels[3]} 种内部路径连通，"
             f"{levels[2]} 种删去任意一维零测集仍路径连通，{levels[1]} 种保证闭集路径连通，"
             f"{levels[0]} 种未要求连通。这是对表中构造的分类，同一份数仍可能有更强的构造。", "",
             "包括 [4454aa 的四张表](certificates/4454aa/README.md)，按母体与份数去重。23 种内部路径连通的有限构造均有保向方案，T16 同时保留前版的镜像实例。每行展示一套构造能同时保证的连通性与取向，末列也列出同一份数下的其他数据。"
             "这些保证适用于按证明完成分带等步骤后的原型。表中的“允许反向”仅描述所选构造。"
             "用到的零测度指一维豪斯多夫测度。", "",
             "这张表只计有完整有限数据的三种母体。无穷族、其他母体及限制性证明见[研究目录](README.md)。"
             "复核方法见[复现指南](REPRODUCE.md)。", "",
             "| 母体 | 份数 | 连通性 | 取向 | 对应说明 | 该份数的全部索引数据 |",
             "|---|---:|---|---|---|---|"]
    for key, rows in entries.items():
        for row in rows:
            for field in ("data", "proof"):
                assert (ROOT / row[field]).is_file(), row
        r = rows[0]
        kind = '只需保向' if r['proper'] else '允许反向'
        links = " · ".join(f"[{e['kind']}]({e['data']})" for e in rows)
        lines.append(f"| {NAMES[key[0]]} | {key[1:]} | {TOPOLOGY[r['topology']]} | {kind} | "
                     f"[{r['kind']}]({r['proof']}) | {links} |")
    lines.extend(["", "本表由 [catalog.py](catalog.py) 按文件内容中的母体和份数生成。"
                  "标注取向时，程序同时计入坐标置换奇偶性和中心反演的符号。"
                  "完整证书与核验器的对应关系以各证明为准。"])
    return {"CATALOG.md": "\n".join(lines) + "\n",
            "docs/examples.js": "const examples = " + json.dumps(entries, ensure_ascii=False,
                                                        indent=2) + ";\n"}


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Use Python without -O")
    for rel, contents in build().items():
        path = ROOT / rel
        if "--check" in sys.argv:
            if path.read_text(encoding="utf-8") != contents:
                sys.exit("Run python3 -B catalog.py to rebuild " + rel)
        else:
            path.write_text(contents, encoding="utf-8")
    print("PASS catalog: T=19 O=27 I=2 distinct (solid, count) pairs")
