# 在先工作与原创性核查

本次核查日期为 2026 年 12 月 30 日（UTC+8）。范围是[总览](README.md)所定义的实心正多面体、有限多面体并、整份全等。以下区分**同一结论是否已有公开证据、方法从何而来、文字或代码是否有直接重合**。三者分别核查。本文记录检索所见，不能证明全球首创、独立发现或无人已先行投稿。

## v0.3.0 的外部证据

### 4454aa 提供的四个构造

[超理论坛第 6 楼](https://chaoli.club/index.php/12478)曾提到正四面体、正八面体的非平凡等分。上版未见对应表格。本次有了可直接检查的材料。4454aa 在 [PR #1](https://github.com/yingqi-z20/platonic-dissections/pull/1) 说明，所交四表是该帖所指成果的一部分。固定比较[提交 b3cd9d0f 中的四表](https://github.com/4454aa/platonic-dissections/tree/b3cd9d0f82c77022d995bd93df9373c09799f07e/certificates/4454aa)。已通过[合并提交 2eaabf5](https://github.com/yingqi-z20/platonic-dissections/commit/2eaabf52856e4c1e8ff2f3622242f2c80aaea0f7)保留作者的五个提交。[四张表](certificates/4454aa/README.md)以 4454aa 署名计入本版 98 条构造记录。它们对应的四个题号在前版已有收录。

| 题目 | 网格参数 | 原型行数 | 细分后旗四面体 | 共享整面分量 | 保向 / 反向放置 | 逐行搬运次数 |
|---|---:|---:|---:|---:|---:|---:|
| T16 | 4 | 62 | 66 | 14 | 8 / 8 | 992 |
| T48 | 4 | 17 | 22 | 8 | 24 / 24 | 816 |
| O32 | 2 | 15 | 15 | 7 | 16 / 16 | 480 |
| O96 | 2 | 5 | 5 | 4 | 48 / 48 | 480 |

用[本项目的覆盖程序](verify.py)核对 2,768 次行搬运。再由[另写的计数程序](audit/external.py)在分母 12 上还原旗顶点、按公共三角面建图、计算连通分量并核对运动的行列式。第二层的整室一行含两个半室，故 T16、T48 的两种计数不同。表中分量按共享整面计算，不推断闭集的路径分量。合并前后分别核查，计数一致。在本项目根目录运行

~~~sh
python3 -B audit/external.py certificates/4454aa
~~~

**归属判断。** 这四个母体与份数在[前版索引](https://github.com/yingqi-z20/platonic-dissections/blob/v0.2.0/CATALOG.md)中已有实例，具体数据与构造应分别署明出处。四表都使用了反向放置，未给出本次保向且内部路径连通的 T16 结论。PR 说明只能将论坛陈述落实到部分结果，仍不能据此确定首次发现时间，也不能排除未公开材料与其他结论重合。[同帖第 15 楼](https://chaoli.club/index.php/12478)指向本项目，未作为独立证据。

### 结论、方法和范围

以 [v0.2.0](https://github.com/yingqi-z20/platonic-dissections/tree/v0.2.0) 为内部比较基准。此次查阅了中英文题名和正文、论坛、GitHub 提交与 PR、MathOverflow、arXiv，并用俄语补查。按母体名结合 congruent dissections、congruent parts、proper isometries、connected、14、28、50、100，以及“正十二面体 全等分割”“正四面体 保向 七等分”等条件查找。对照模型包括是否要求各份相似、凸、保向或连通，以及三维实心与表面铺砌的区别。

| 主张 | 与已有材料的关系 | 本轮可以支持的表述 |
|---|---|---|
| [T8](research29/main/T8/README.md)、[T16](research29/main/T16/connected.md) | 对称群给出普通八等分。T16 上版已有允许镜像的内部连通解。另见上述 PR 和[四面体等分讨论](https://mathoverflow.net/questions/471611/on-cutting-tetrahedrons-into-mutually-congruent-pieces) | 这里只把同时保向、内部路径连通的具体构造及指定模型内的尺度论证列作项目进展 |
| [I14 与 I28](research29/D14/ico/README.md) | I14 延续上版七点图，已有存在性稿。I28 用双旗 | 此次给出直接坐标，I28 同时新增项目覆盖。未在所查资料中找到相同的两套坐标 |
| [D14、D28、D100、D140、I50、I100](research29/README.md) | 延续本项目的黄金坐标、五点图与七点杆。D14 前版停在局部模板。I50 有别于 D50 的边界几何 | 是相对前版增加的份数。未找到相同模型下的对应公开证明，手证仍需审查 |
| [D、I 的无穷族](families29/README.md) | 六倍数已有一般解，此处加强保向性。二进位点列包含若干此前已知项，D100 单项另证 | 仅对增加的取向、参数范围与接合方法作比较。有限群、傅里叶分解、单位根和群环工具本身已有文献基础 |
| [保向 T7](research29/main/T7/README.md)、[T5](research29/T5/README.md)、[T11](research29/T11/README.md)、[O13](research29/O13/README.md) | 前版已有 T5 稠密性、T7 有限朝向归约、T11 半空间铺法与 O13 双原像限制。下列 Babanskyy 材料另有模型条件 | 新增必要条件、边界装填或限定排除。均未主张解决相应的一般存在性问题 |

另查 [4454aa 的蜂窝铺砌](https://github.com/4454aa/regular-honeycomb-tilings/tree/1777518f53c4c2c74c85bded12463a296ae99e2b)、[翻面分割项目](https://github.com/4454aa/inside-out-dissections/tree/45c212dc568b9168e98ac99e407c7a351b4fedd9)及 [Akpanya 等的翻面分割论文](https://arxiv.org/abs/2411.06584)。蜂窝与表面问题、分割后把边界翻到内部的重组问题，目标条件各异，不能直接充当本问题的证明。检索尚未穷尽各语种和未索引材料，**不据此主张首创、独立发现或优先发表**。

以下 v0.2.0 与首版两节保留当时的核查范围，其中关于论坛资料可得性的判断以本节为准。

## v0.2.0 增量核查

核查截至 2026 年 12 月 27 日（UTC+8）。先以 [v0.1.0](https://github.com/yingqi-z20/platonic-dissections/tree/v0.1.0) 作为项目内基线，再比对外部材料。项目内首次公开、可复查的计算增量、文献优先权是三个问题。网站和论坛对本仓库的转引不构成独立复现。

| 结果 | 与旧版的关系 | 外部比对和可支持的判断 |
|---|---|---|
| [T16 内部路径连通](connected/T16.md) | [原 T16](https://github.com/yingqi-z20/platonic-dissections/blob/v0.1.0/certificates/T16.json) 已经给出允许反射的解。本次改用三套旗铺法，另附坐标和有向边界检查 | [MathOverflow 的提问](https://mathoverflow.net/questions/471611/on-cutting-tetrahedrons-into-mutually-congruent-pieces)明确提及 16、20。该页[回答](https://mathoverflow.net/questions/471611/on-cutting-tetrahedrons-into-mutually-congruent-pieces/472053)讨论非正四面体的八等分迭代和 Hill 单纯形。这里同时要求正四面体与内部路径连通。不能把 T16 存在性再计一次 |
| [T32、T64 和八倍数族](connected/grid-family.md) | 原来的八倍数族已有存在性。此处加强连通性。120 份直接沿用六倍数证明 | [三连杆文献](https://imi.pmf.kg.ac.rs/kjm/pub/kjom493/kjm_49_3-9.pdf)的有符号铺法和常规的有限傅里叶分析属于背景。这里的具体问题是把整数关系转成正四面体内实际、无重叠的铺法，再保证连通。未找到同一保证的外部证明 |
| [O27](connected/O27.md)、[O51](octa5/正八面体五十一等分.md)和[两组奇数分类](octa5/两组奇数排除.md) | [旧稿](https://github.com/yingqi-z20/platonic-dissections/blob/v0.1.0/octa5/两组奇数排除.md)已把 13、27、51 列为候选。本次增加两张正例、O27 的内部连通加强和 [O13 的限定排除](octa5/pairs13/README.md) | [论坛第 6 楼](https://chaoli.club/index.php/12478)是可能重合的直接线索。重查所链接仓库的分支与当前提交，未见能对比星心表、平移和连通性的三维数据。无法断定独立性。O13 的结论以两个中心原像及母体对称朝向为前提 |
| [D32](golden/d32.md)、[D50](smallgold/D50.md)、[I14](golden/i14.md)、[I 的六倍数族](smallgold/I6.md) | 跨板校正延续本项目的 [I32](golden/i32.md)。原来 I 的十二倍数、十五倍数和 18 份已有构造。新稿覆盖的 [I42](smallgold/I42.md) 同时有第二条路线 | 核查了下列两项平面多边形工作及 [Akiyama 等人的对称分割](https://doi.org/10.1007/s10711-009-9415-9)。未定位到具有相同母体、份数和假设的外部构造。黄金坐标下的具体局部表可比较，整体论证仍需独立审读 |
| [T5 顶角、法线系与直径条件](orientation.md)和 [T7 有限朝向限制](tetra7/INDEX.md) | T5 的群稠密性已在上版。新增原像数、同向分支和非同向子情形的限制。T7 纯保向仍未解 | [Babanskyy 的主张范围](https://github.com/aconsciousfractal/Congruent-Dissections-of-the-Regular-Tetrahedron/blob/9d29adff0ea51ecf90636515c504f55ef2811d32/PUBLIC_CLAIM_BOUNDARY.md)依赖凸性和 BRH。本项允许非凸与不连通，得到必要条件。两者不能合并成一般无解 |
| [实际对称](decidability/motion-kernel.md)、[有限商](decidability/finite-quotient.md)、[离散放置](decidability/discrete.md) | 新稿把只看朝向的条件加强到完整运动，同时增加给定运动的精确核验程序 | 旗量与等分解可对照 [Lev–Liu](https://arxiv.org/abs/1804.09920)。有限商的归一化秩极限有 [Lück 的逼近定理](https://www.math.uni-bonn.de/people/lueck/data/r.pdf)等背景。这里需要另审几何到卷积算子的转化。未核定各推论的独立优先权 |
| [正方体固定 12 份的限域归约](decidability/cube.md) | 延续本项目固定 D、I 的 180 份限域归约，改变母体和份数。允许区域仍作为输入 | [Demaine 与 Langerman 的三维预印本](https://arxiv.org/abs/2610.12392)输入一个多立方体，问能否用其平移铺满整个空间。本文的母体有界，原型未知，另有允许区域。两种命题的输入和量词有别。没有据此宣称普通等分问题不可判定 |

增量检索使用中英文、俄语的立体名与 16、27、32、50、51、14、6n 等份数，结合 connected、nonconvex、congruent dissection、monohedral、symmetry、tiling group algebra、undecidability 等词。另查 GitHub 公开仓库、arXiv 题录与全文检索、数学问答和上述讨论串。下方四个比对仓库的最新提交均与原抽样版本一致。没有以手稿的生成时间、Git 提交时间或搜索排名证明发现日期。

## 首版结果与方法来源

| 本版结果 | 最接近的公开材料 | 本次判断 |
|---|---|---|
| 正方体任意份数，其他立体对称群阶的约数 | 平行分层及有限群基本域。正四面体的 8 个经典份数见 [Math Stack Exchange](https://math.stackexchange.com/questions/4132085)。Akiyama、Maehara、Nakamura、Sato 的 [Element number of the Platonic solids](https://doi.org/10.1007/s10711-009-9415-9)（2009 年在线发表，第 4 节图 5）具体给出二、四、八份的逐次平分 | 作为基准，不计新增。即使改用新证书，也不能重新主张这些份数的存在性 |
| [正四面体 7 份](tetra7/README.md)，[9、15 等内部连通实例](connected/README.md)及 [16、20 份](certificates/README.md) | 2021 年的[原问题](https://math.stackexchange.com/questions/4132085)已有四面体与八面体蜂窝的想法。[MathOverflow 2024](https://mathoverflow.net/questions/471611)要求连通，回答包括非正四面体及 Hill 单纯形 | 所查材料没有给出同一正四面体上的这些具体证书。蜂窝思路已有出处。论坛线索仍未消歧 |
| [正八面体 5 份](five/README.md)、[7、11、21 等奇数份](octa5/README.md)、[22 份](eleven/double.md) | 超理论坛第 6 楼，另有平面正六边形的 5、7 份[背景及文献](https://github.com/dtq1997/polygon-dissection) | 未定位到同份数、同实心母体和同连通要求的在先构造。5 份可保向且内部路径连通，值得单独比较。一般的非平凡等分已有在先报告 |
| [正四面体及正八面体的 $6n$](general/connected-6k.md)、[四倍数族](unbounded/INDEX.md) | [Muzika Dizdarević、Timotijević、Živaljević，2025，定理 2.1](https://imi.pmf.kg.ac.rs/kjm/pub/kjom493/kjm_49_3-9.pdf)给出离散四面体三连杆的**有符号**铺砌判据 | 符号关系及该判据带来的必要条件已有在先工作。本版需要额外证明非负、无重叠、边界有限的实铺和三维装配。未找到覆盖整个结论的早期证明，长篇构造待审 |
| [十二面体、二十面体的各族](golden/README.md)及[十二面体的 $6n$](smallgold/D6.md) | [Qian Tang 的二维工作](https://github.com/dtq1997/polygon-dissection/tree/cca097a75c1275f8a2d561c9a6cfe4070d8b05ca)和 [4454aa 手稿](https://github.com/4454aa/even-sided-regular-polygons-in-eight/blob/58164fb0e1e9445e7ec496ec8349800b1ea84c4a/proof/proof.tex) | 奇度边集、半边匹配、边界扩张等方法有明确来源。本版在三维中处理黄金比例坐标、三相位、格板及边界校正。没有查到同等一般性的已发表结果。不能把族中已知对称份数算作新例 |
| [正四面体 5 份的有限取向群排除](arcs/README.md)及[运动群闭包](arcs/dense.md) | Oleksiy Babanskyy 的 [2026 年手稿及主张边界](https://github.com/aconsciousfractal/Congruent-Dissections-of-the-Regular-Tetrahedron/blob/9d29adff0ea51ecf90636515c504f55ef2811d32/PUBLIC_CLAIM_BOUNDARY.md)在凸性和边界角色一致性 BRH 下排除五等分 | BRH 要求原型有固定一组面，每次放置都恰由这些面暴露在母体边界。本版约束相对方向所生成的群，可允许非凸和不连通。两项假设不同，未据此推出一般无解。对方已从现行论证中撤出的旧证明不计入在先定理 |
| [统一网格的限制](tetra7/midpoints.md)和[七等分保向障碍](tetra7/README.md) | Babanskyy 的 [Coxeter 分割](https://github.com/aconsciousfractal/Congruent-Coxeter-pure-partitions-of-the-regular-tetrahedron/tree/378d57f14091a624bc192629c7ed021346ad6dc8)和 [非凸图谱](https://github.com/aconsciousfractal/FCIG-Nonconvex-Coxeter-Pure-Atlas/tree/37218822927b314d6f61fad96e4b253e43c99b79)在固定的 24 个基本室上作分类 | 一般的群作用和精确覆盖已有广泛使用。此处的分母 14 或 21 会引入平移和更细的格点，超出固定 24 室的枚举范围 |
| [有界判定与半可判定](decidability/bounded.md) | [Basu 的实代数几何综述](https://arxiv.org/abs/1409.1534)介绍实闭域有效量词消去 | 这是标准方法的应用。可以核查给定编码与凸片数上界，不能将通用判定原理标为本项目首创 |
| [平移秩](decidability/translation-rank.md)、[有限抵消](decidability/cancellation.md)、[公共不动点](decidability/common-point.md) | [Lev 与 Liu](https://arxiv.org/abs/1804.09920)研究格平移多重铺砌与等分解，提供旗量背景 | 旗量方法有来源。本版给出正多面体、可变取向与具体群条件下的推论。当前检索不足以判定各个引理的优先权 |
| [原型限域的不可判定性](decidability/free-motions.md)和[移动切面](decidability/single-cut.md) | [Demaine 与 Langerman，SoCG 2025](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SoCG.2025.39)考虑三个给定多边形能否铺平面 | 母体、输入和量词均不同。本版把限制区域作为输入，固定正十二或二十面体和 180 份。只称归约稿，尚需独立核查。一般问题的可判定性仍未解决 |

首版最后补入的[奇数份共同轴](decidability/odd-axis.md)、[近棱方向](tetra5/near-edge.md)、[两对顶点的直径上界](pairs/aligned-gap.md)、[转过 45° 的立方体旋转群](tetra7/twist_pair.md)等是有额外前提的排除或必要条件。已纳入下方的文字和代码抽查，未逐条判定其数学优先权。

### 如何逐项比对

同一个母体和份数可能已有弱版本。若找到更早的闭集路径连通构造，应把存在性归给在先工作，再比较是否能去掉反射、改成内部路径连通或简化数据。若只有示意图，需检查整份是否只用一次等距。等体积、表面拼图、相似小母体、任意分块重拼以及非正四面体都可能看似相关，却回答不同的问题。

两项可直接复算的区别如下。

- [三连杆](unbounded/bounds.md)使用同一尺度 27 的三张离散板。按文献的边长计数，板的尺寸为 27、26、25，在已知模 27 允许类内。[附表](unbounded/k3.json)给出 1,218、1,092、975 根实际杆，检查器逐点核对。算术相容只提供必要条件。
- [分带引理](connected/lemma.md)使用**同一组放置**下的多套原型。在相邻旗四面体两侧交替选择两对边，使所选带在公共面内有正面积交集。这一步关乎内部连通性，不能从体积或闭集在顶点相触得出。

## 检索范围

本次查阅中英文公开网页、Math Stack Exchange、MathOverflow、超理论坛、GitHub 仓库与提交、arXiv 题录与全文检索、所列期刊及会议原文，并用俄语补查正四面体及正八面体的切分。代表检索式如下，平台索引会变化。

- `"regular tetrahedron" "congruent pieces" arbitrary many dissection connected`，`"regular octahedron" "congruent parts"`，结合 five、seven、11、16、20 以及 odd、common axis、rotation group 等。
- `regular dodecahedron regular icosahedron congruent pieces dissection`，`tetrahedron tribones signed tiling 27`，`monohedral tiling common fixed point`。
- `正四面体 全等 七等分`，`正八面体 五等分`，`正多面体 全等等分`，`правильный тетраэдр разрезать на равные части`。
- `tetrahedron dissection congruent`，`octahedron dissection` 及 GitHub 的 `in:readme` 组合。交叉检查相关作者的公开项目，重点阅读各自限定的结论范围。
- `undecidability dissection congruent pieces polygon prescribed isometries`，再核对受限版本的输入和计算模型。

未穷尽非公开通讯、未索引预印本、书刊和其他语种材料。项目内部的二维平行研究也启发了若干判定稿，个别稿件在开头说明来源。其未公开的笔记没有被当作外部先例。没有对每一条辅助不等式或每一个模型筛选分别作全球新颖性检索。

## 文字与代码的有限抽查

[可复算脚本](audit/compare.py)对以下四个固定快照中的 9 份文件做去空白的连续字符匹配，外部文件不随本仓库发布。每份材料单独处理，不跨文件拼接。

| 本地参考目录名 | 固定快照 | 样本 |
|---|---|---|
| `4454aa` | [58164fb0](https://github.com/4454aa/even-sided-regular-polygons-in-eight/tree/58164fb0e1e9445e7ec496ec8349800b1ea84c4a) | `proof/proof.tex`、`proof/sector3.md`、`proof/check8.py`、`decagon/verify.py`、`octagon/verify.py` |
| `dtq1997` | [8e810eca](https://github.com/dtq1997/polygon-dissection/tree/8e810ecad860ca72449ed6d233bb2cb40adda761) | `README.zh-CN.md` |
| `brh` | [9d29adff](https://github.com/aconsciousfractal/Congruent-Dissections-of-the-Regular-Tetrahedron/tree/9d29adff0ea51ecf90636515c504f55ef2811d32) | `scripts/independent_verifier.py`、`scripts/n5_brh_conditional_certificate.py` |
| `coxeter` | [378d57f1](https://github.com/aconsciousfractal/Congruent-Coxeter-pure-partitions-of-the-regular-tetrahedron/tree/378d57f14091a624bc192629c7ed021346ad6dc8) | `src/tile_cover.py` |

将以上目录放在同一参考目录下，运行 `python3 -B audit/compare.py /path/to/references`。脚本只读取本地文件。v0.3.0 的[命中清单](audit/overlap.txt)包括所有层级的研究目录与根目录两篇专题、三个入口脚本。未计网页、演示、编辑导读或审查工具。

| 本版样本 | 外部样本 | 连续非空白字符 | 至少命中一次的文件对 |
|---|---:|---:|---:|
| 500 篇研究正文 | 3 篇 | 30 | 0 |
| 1227 份计算源码 | 6 份 Python | 64 | 23 |

[命中清单](audit/overlap.txt)按最大匹配段给出两边文件的行号，行号从 1 开始。23 对命中（最长 77 个非空白字符）均集中在常规导入语句、主程序入口和禁止关闭断言的提示一带。检查中未见完整算法段落的直接重合。这里的阈值是便于复算的抽查参数。该测试发现不了改写、翻译、相同数学思想或未纳入的来源，也没有验证原始发现过程。**未检出相同段落不能证明原创性。**

[回到研究目录](README.md) · [提交更早来源或更正](https://github.com/yingqi-z20/platonic-dissections/issues)
