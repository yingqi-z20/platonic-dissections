# 如何复核这些等分

[研究目录](README.md) · [48 种有限实例](CATALOG.md) · [独立核验的原理](audit/README.md) · [本版核查](audit/v3.md) · [在先工作](PRIOR-ART.md)

v0.3.0 收录至 2026 年 12 月 30 日。新增内容的重算范围见[发布核查](audit/v3.md)。前版[分组输出](audit/replay.txt)保留原始版本标记。各目录的阶段记录仅反映相应计算当时的范围。

先分清三个问题。

1. **每个目标是否恰好覆盖一次？** 有限数据可以重放，还可以从目标反查原型、核对坐标，或故意改动数据验证程序会报错。
2. **由此能得到所说的三维原型吗？** 要检查细分、公共边界和连通性的论证。某一套种子上的分量数未必等于混合后的分量数。
3. **能否推出一般族或一整类放置的排除？** 要单独审读归约的完备性、计算范围、有限性和全局拼接。某个模型无解只排除了这个模型。

## v0.3.0 的复核入口

从项目根目录运行，使用 Python 3.10 或更新版本，启用断言。下面这组命令只需标准库。

~~~sh
python3 -B lookup.py --check
python3 -B research29/index.py --check
python3 -B catalog.py --check
python3 -B audit/counts.py
python3 -B audit/external.py certificates/4454aa
python3 -B research29/main/vertices/check_examples.py
python3 -B audit/coordinates.py
python3 -B audit/ico.py
python3 -B research29/main/T7/compare.py
~~~

[程序说明](audit/README.md)解释如何检查有向边界和黄金比坐标。前一程序同时查 T8 和前版含镜像的 T16。新的保向 T16 需按[五套证书的论证](research29/main/T16/connected.md)另验。

以下命令需要 C++17 编译器。第一条依次运行两个新增目录的构造检查、七张顶点平移表、T7 归档比对、版本对照表及 4454aa 的四份替代证书检查。T16 的图计算会占用较多内存。第二、三条重新执行 T7 前置程序和最后 40 个分片，运行时间较长。请保留编译时的断言。

~~~sh
python3 -B recheck.py new
python3 -B research29/main/T7/prior.py
python3 -B research29/main/T7/verify.py -j 4
~~~

[续研复核](research29/复核.md)与[无穷族复核](families29/收尾.md)解释各程序的边界。T5、T11、O13 的受限分支需独立运行。以下是可选的例子，部分需要安装 python-sat 和 z3-solver。在可写副本中重建 T11 的派生文件。

~~~sh
python3 -B research29/O13/certificate/verify.py
python3 -B research29/O13/locus/verify.py
python3 -B research29/O13/locus/verify.py 1
python3 -B research29/O13/three/proof.py
(cd research29/T11 && sh border.sh && python3 -B multi/check.py && sh three/replay.sh)
~~~

首个 O13 程序需要支持相应求解器的 python-sat。中间两个针对相同末轮输入，以两种编码调用 Z3。最后一个 O13 程序只检验[指定的多来源和共棱分支](research29/O13/three/README.md)。早期停下的任意子集单来源探索没有随包附上所有中间数据。

## v0.2.0 的完整构造与交叉检查

从解压得到的项目根目录运行，Python 3.10 或更新版本，保留断言，不设 `PYTHONOPTIMIZE`，不用 `-O`。下列 Python 核验器只使用标准库。

~~~sh
python3 -B audit/coordinates.py
python3 -B audit/oct_inverse.py
python3 -B audit/negative.py
python3 -B octa5/verify27.py
python3 -B octa5/verify51.py
python3 -B connected/check_o27.py --full
~~~

* **含镜像的 T16** 的整数坐标检验得到每份 3,096 个凸块、3,095 条正面积接触的生成树边。16 个像与母体的有向边界之差为零。从三维坐标即可重做，不需要生成这些坐标的搜索器。
* **O27** 的单表和混合构造的九张表各核对 944,136 个目标。后者还由实际三角面得到沿面连通的 23,099 个胞体。内部路径连通要再用[同时细分](connected/O27.md)与[分带引理](connected/lemma.md)。
* **O51** 的 3,771,552 个目标均恰好命中一次。[内部连通障碍](octa5/正八面体五十一等分.md)只适用于该文给出的放置组。
* **反例测试** 在临时副本中分别改动一个平移量或一个三进制位，六个改动均被拒绝，原始数据保持不变。

## 首版的两个小实例

从仓库根目录运行。Python 3.10 以上版本即可，无需安装外部包。保留断言，勿用 `-O` 或设置 `PYTHONOPTIMIZE`。

```sh
python3 -B five/check.py
python3 -B tetra7/check.py --original
python3 -B tetra7/backward.py
```

### 正八面体五等分

[整数检查器](five/check.py)读取 [8,981 字节的种子](five/seed5.z)。每份 19,176 个秩区域的五个像覆盖 95,880 个目标区域。细分后对应每份 102,336 个旗四面体。六套原型的支撑并集包含 8,649 个沿面连通的完整胞体。由[几何论证](five/README.md)和[分带引理](connected/lemma.md)得到内部路径连通性。演示中每份 3,196 个完整胞体的模型是[另一个构造](octa5/正八面体五等分.md)。

### 正四面体七等分

[正向检查](tetra7/check.py)由 [2,213 字节的表](tetra7/t7.hex)生成三套解，每套应显示 `4728 x 7 = 33096 chambers`。[逆向检查](tetra7/backward.py)不导入前一程序。它从几何顶点、棱和面枚举目标旗，再应用七个逆变换来查表。两种程序共享原始数据及[构造定义](tetra7/README.md)，计算覆盖的方向不同。

预期逆向输出为

```text
PASS 132048 target flag/band pairs, 18864 prototype bands, one cross-edge component
```

这里的 132,048 计入了细分后的旗和三条带。不能把它与单张表的 33,096 个室直接比较。沿边连通仍允许路径经过边，不能据此推出内部路径连通。

## 分组重放

[新入口](recheck.py)和[首版入口](reproduce.py)都从项目根目录运行。前者纳入新增结果。后者保留旧命令，下文只使用其中若干组。不要将旧入口的 `all` 当作本版全部检查。以下几组有部分重合，程序输出不能简单相加。旧入口的 `counts`、`seven` 所用程序及输入数据沿用首版，原始结果可查[首版重放记录](https://github.com/yingqi-z20/platonic-dissections/blob/v0.1.0/audit/replay.txt#L529-L691)。本版记录集中列出新增检查及选取重跑的项目。

~~~sh
python3 -B recheck.py examples connected
python3 -B recheck.py families models logic
python3 -B recheck.py audit
python3 -B decidability/verify.py --z3
~~~

| 组 | 本次复算内容 | 仍需阅读的论证 |
|---|---|---|
| `examples`、`connected` | 基础表、正八面体奇数份及 22 份、连通构造、导出坐标、翻倍及候选表 | [构造说明](connected/README.md)中的连通化与取向 |
| `families` | [格杆](unbounded/README.md)、[黄金坐标](golden/README.md)和接合样本、[小尺度模板](smallgold/README.md)、[45 份](fortyfive/README.md) | 局部条件如何在任意足够大尺度上同时实现 |
| `models` | 受限角部、板、偏移和朝向条件 | 各子模型的假设 |
| `logic`、`--z3` | [可判定性目录](decidability/README.md)的局部检查、给定放置、旗量、矩阵、归约构件及九个可选有界样例 | 受限输入如何编码，归约的充要性。一般可判定性仍未决 |
| `audit` | 上述三个独立程序、I14 局部逆查、D32 另抽查 72 个窗口、D50 特征遍历、交叉格子的单位根和 D8 标签 | [方法与局限](audit/README.md)。D32、D50、I14、I 的六倍数和格子族没有逐块展开最终大原型 |

### 受限模型与排除程序

部分遍历耗时较长。建议按要审查的命题分别运行。

~~~sh
python3 -B recheck.py aligned t5 matched --jobs 2
python3 -B recheck.py arcs local --ubsan
python3 -B recheck.py restricted seven sat
python3 -B reproduce.py groups grid counts seven smt
~~~

* **T5。** `aligned` 覆盖 [三加一的同向分支](braid/README.md)及依赖的限制。`t5` 依次执行 [26 项检验](tetra5/INDEX.md)和[双原像](pairs/README.md)各项，包括布局 17、29、41。`matched` 检查[相配尖端](twins/matched.md)的 48 张图及剩余盒。`arcs` 和 `local` 另开启未定义行为检测，复算五个角度区间、两个边界表及四循环局部条件。没有对整套 T5 声称完成未定义行为检测，也未排除所有放置。
* **T7。** 新入口的 `seven` 逐个编译[六个程序](audit/seven.py)，对比运行输出与原记录，忽略空白差异。旧入口的 `seven` 重放早期取向与角部限制，`grid` 检查两级网格。有限朝向群下的保向三加一分支仍需研究，未完成的连续角度搜索未纳入结论。
* **其他限制。** `restricted` 重放 [connected](connected/README.md) 的限定排除。`groups` 检查有限群与倾斜分支。`counts`、`sat` 检查顶点偏移、21 份角部及其他指定模型。[正八面体 13 份](octa5/pairs13/README.md)的 255 个残余实例由两种求解器各自全部判为不可满足，共用同一归约和编码。不能推广到一般 13 等分。
* **有界编码。** `smt` 以一份且最多一个四面体为例，正四面体得到 `sat`，正二十面体得到 `unsat`。这是对[编码器](decidability/bounded.py)的小规模自检。

### 环境

使用 Python 3.12.16 和 3.14.7。部分受限枚举需 C++17 编译器及有符号 128 位整数扩展，本次用 Apple Clang 21。`--jobs` 只控制相配尖端的并行图数。`--ubsan` 需编译器支持相应检测。`arcs` 还需 GMP 和 C++ 接口，可用 `GMP_PREFIX` 指定包含 `include` 和 `lib` 的前缀。

`sat` 需要含 Glucose 4 和 CaDiCaL 1.9.5 的 `python-sat`，`smt` 和 `--z3` 需要 `z3-solver`。本次使用 Python 3.12，包版本分别为 `1.9.dev27`、`5.5.0.0`。依赖版本或浮点选路可能影响遍历顺序和统计量。

## 查询页与剖切演示

[在线查询](https://platonic-dissections.zhangyingqi-150.chatgpt.site/)和解压后的 [docs/index.html](docs/index.html) 使用相同数据。也可单独下载 [T8 截面](docs/t8.html)、[含镜像的 T16 截面](docs/t16.html) 或 [O5 三维演示](docs/octahedron.html) 离线打开。正文与坐标的在线链接需联网。

~~~sh
python3 -B lookup.py --check
python3 -B catalog.py --check
python3 -B demo/build_t16.py --check
node audit/index.cjs
node audit/sections.cjs
node demo/tests/verify.cjs
node demo/tests/verify-bands.cjs
~~~

* 使用 Node.js 24，无需安装前端依赖。查询测试将全部 600 行与网页逻辑对照，核对有限实例表、30 份以内的未决清单，再检查 1 至 500 份范围内引用的文件。拥有旧标签的 Git 检出可加跑 `node audit/index.cjs --compare` 重算版本差异。48 种显式数据包含在 302 项中。
* [T8 页面](https://platonic-dissections.zhangyingqi-150.chatgpt.site/t8.html)和含镜像的 [T16 页面](https://platonic-dissections.zhangyingqi-150.chatgpt.site/t16.html)嵌入完整坐标。原预览中，过早转为浮点数会使部分截面少画。现用整数比较齐次坐标并确定凸包，再转为浮点数绘图。每例三个方向各检查 1,152 个高度，T8 的行列式用 BigInt 计算，面积相对误差须低于 $10^{-10}$。这个测试无法排除重叠与空缺恰好抵消，三维覆盖另由整数程序验证。
* O5 核对 15,980 个完整胞体、575,280 个分带归属、8,649 个胞体的实际三角面邻接、79 个截面和 2,800 条视线。重建时运行 `node demo/sync-seed.cjs` 和 `node demo/build.cjs`。重建 T8 和 T16 时运行 `python3 -B demo/build_t16.py`。

[在先工作及文字代码抽查](PRIOR-ART.md)另列来源。以上工作均为研究稿的内部复核，未经同行评议或证明助理验证。
