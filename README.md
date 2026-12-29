# 正多面体的全等分割

[查询任意份数](https://platonic-dissections.zhangyingqi-150.chatgpt.site/) · [八等分截面](https://platonic-dissections.zhangyingqi-150.chatgpt.site/t8.html) · [八面体演示](https://platonic-dissections.zhangyingqi-150.chatgpt.site/octahedron.html) · [48 种有限实例](CATALOG.md) · [1 至 120 份总表](份数表.csv) · [未决问题](问题清单.md) · [在先工作](PRIOR-ART.md) · [复核](REPRODUCE.md) · [下载](https://github.com/yingqi-z20/platonic-dissections/releases/tag/v0.3.0) · [English](ENGLISH.md)

**正四面体的 8 份和 16 份构造都能同时做到保向、内部路径连通。** 正二十面体的 14 份和 28 份有可逐块复核的坐标。正十二面体的 14、28、100、140 份以及正二十面体的 50、100 份有构造稿，其中大尺度拼接仍需审读。

本项目整理多次 Codex 辅助研究的成果，供公开核验。**未经同行评议或形式化证明，不主张优先权。** 感谢 [4454aa](https://github.com/4454aa) 通过 [PR #1](https://github.com/yingqi-z20/platonic-dissections/pull/1) 分享四个简洁的等分构造，让大家能直接复核正四面体和正八面体的等分方案！[四张表](certificates/4454aa/README.md)均已合并，详见[逐项对照](PRIOR-ART.md)。[本版核查记录](audit/v3.md)列出实际重算范围与勘误。

## v0.3.0 的主要变化

| 结果 | 读者可以核对什么 | 尚需审阅什么 |
|---|---|---|
| [T8](research29/main/T8/README.md) | 6,192 个凸包和八个保向等距。[整数边界检查](audit/coordinates.py)与[交互截面](https://platonic-dissections.zhangyingqi-150.chatgpt.site/t8.html) | 最小尺度仅针对指定的顶点平移模型 |
| [T16](research29/main/T16/connected.md) | [五套共 35 张表](research29/main/T16/数据.md)和共享面图。原[镜像实例](https://platonic-dissections.zhangyingqi-150.chatgpt.site/t16.html)仍可查看 | 需配合交替回路和分带证明。尺度 640 的[最小性](research29/main/T16/scale.md)仅限母体旋转群与至多两个预平移 |
| [I14、I28](research29/D14/ico/README.md) | 两份原型各有 5,910 个凸包。[从目标反查](audit/ico.py)分别核对 82,740 和 165,480 块。I14 保向，I28 用镜像 | 未要求连通。I14 的一般存在性前版已收录 |
| [D、I 的其他单项](research29/README.md) | 包括 D14、I50 的保向构造。逐项给出模板、代数或局部铺法核验 | 从有限模板到任意大板、跨板校正与几何还原依赖文字论证 |
| [D、I 的无穷族](families29/README.md) | $6n$ 可保向。允许镜像时，两体有 $20\cdot 2^r$（$r\ge0$），D 另有 $100\cdot 2^r$（$r\ge1$） | 不保证连通，未逐一生成任意参数的全量坐标。D100 另有单项证明 |
| [保向 T7 的必要条件](research29/main/T7/README.md) | 有限旋转群末支的 40 个分片。若存在保向解，相对运动生成的群在 $\mathrm{SE}(3)$ 中稠密 | 计算机辅助证明稿。保向存在性仍未解决，允许反射的[七等分](tetra7/README.md)已有构造 |

**两种计数。** [有限实例表](CATALOG.md)收录可按数据与规则重建的 98 条构造记录（含 4454aa 的四条），按母体和份数去重得 **48 种**，含 T 19、O 27、I 2。相对[上一版](https://github.com/yingqi-z20/platonic-dissections/releases/tag/v0.2.0)新增 T8、T24、T28、I14、I28。23 种可同时做到保向与内部路径连通。

[总表](份数表.csv)包括基础构造与一般证明稿。每种母体各查 1 至 120 份，600 个组合中收录 **302 项**，含 170 项基础构造与 132 项其他构造。相对上版 296 项，[新增六项](research29/份数表.csv)为 D14、D28、D100、I28、I50、I100。将范围扩展到一百万份，[对照脚本](audit/counts.py)统计 D 多 29 项、I 多 15 项。计数反映本项目的收录范围。

## 问题与约定

给定实心正多面体 $P$ 和正整数 $k$，求有限个满维闭凸多面体的并 $Q$ 和 $k$ 个欧氏等距 $g_i$，满足

$$
P=\bigcup_{i=1}^k g_iQ,\qquad
\operatorname{int}(g_iQ)\cap\operatorname{int}(g_jQ)=\varnothing\quad(i\ne j).
$$

每份的所有凸块都随同一个等距变换一起移动。允许共享边界、镜像和不连通。**保向**只用旋转和平移。**闭集路径连通**允许经过棱和顶点。**内部路径连通**要求内点之间能通过全程位于内部的路径相连。没有要求各份凸、与母体相似、同胚于球或可无碰撞拆出。

## 覆盖范围

$n$ 表示任意正整数。基础构造包括对称群阶的所有约数，正方体再用平行分层覆盖所有份数。各行允许重合。未列入的份数不代表无解。

| 母体 | 基础构造 | 无穷族 | 其他构造 | 1 至 120 份 |
|---|---|---|---|---:|
| T 正四面体 | 24 的约数 | [四倍数](unbounded/INDEX.md)、[六倍数](general/connected-6k.md) | [7](tetra7/README.md)、[9、15](connected/README.md)、[10、14](certificates/README.md) | 48 |
| C 正方体 | 任意正整数 | 平行分层 | 均保向且内部路径连通 | 120 |
| O 正八面体 | 48 的约数 | [四倍数](general/connected-4k-O.md)、[六倍数](general/connected-6k.md) | [5](five/README.md)、[7、21、51](octa5/README.md)、[9、10、14、15](connected/README.md)、[11](eleven/README.md)、[22](eleven/double.md)、[27](connected/O27.md) | 54 |
| D 正十二面体 | 120 的约数 | [六倍数](families29/proper/README.md)、[十五倍数](golden/fifteen.md)、[二进位与最高位乘五](families29/README.md) | [14、28、140](research29/D14/README.md)、[16](golden/README.md)、[32](golden/d32.md)、[50](smallgold/D50.md)、[80](golden/proper.md)、[100](research29/main/bars/D100.md)、[160](golden/star160.md) | 40 |
| I 正二十面体 | 120 的约数 | [六倍数](families29/proper/README.md)、[十五倍数](golden/fifteen.md)、[二进位](families29/gold/I20.md) | [14、28](research29/D14/ico/README.md)、[16](golden/README.md)、[32](golden/i32.md)、[50](research29/main/I50/README.md)、[80](golden/proper.md)、[100](research29/main/bars/I100.md)、[160](golden/star160.md) | 40 |

T、O 的全部 $6n$ 和 O 的全部 $4n$ 可保向且内部路径连通。T 的 [4 倍奇数](unbounded/connected_odd.md)允许反射且内部路径连通。D、I 的 $6n$、$15n$、[18 份](smallgold/README.md)、[80 份](golden/proper.md)另有保向构造。无穷族需要审查从局部铺法到全局分割和有限多面体性的论证。

### 基础构造为何成立

母体的全对称群 $G$ 分别有 24、48、48、120、120 个元素。若有阶 $k$ 的子群，取一个一般点在该子群下的 $k$ 个轨道点，按距离最近作闭 Voronoi 区域并与母体相交，即得全等的凸区域。若有指数 $k$ 的子群 $H$，取 $G$ 的一个基本室，把 $H$ 的各像合为原型，各左陪集给出一份。后者不要求连通。

T 的群是 $S_4$，O 的群是 $S_4\times C_2$。$S_4$ 有阶 1、2、3、4、6、8、12、24 的子群，其中 8 阶可用保存一组两两配对的置换。O 还可与中心反演作直积。D、I 的旋转群是 $A_5$，全群为 $A_5\times C_2$。$A_5$ 中可取阶 1、2、3、4、5、6、10、12、60 的子群，其中 6 和 10 可取三阶和五阶循环群的正规化子。再取指数、乘中心反演，合起来覆盖 120 的每个约数。C 的平行分层直接给出任意 $k$ 个全等长方体。

## 从两个小实例入手

[正四面体七等分](tetra7/README.md)的原型删去任意一维豪斯多夫零测集仍路径连通。现有放置有[内部连通障碍](connected/T7-obstruction.md)。[正八面体五等分](five/README.md)可保向且内部路径连通。下图链接到三维演示，内含两套不同原型的说明。

[![正八面体五等分交互演示](demo/preview.png)](https://platonic-dissections.zhangyingqi-150.chatgpt.site/octahedron.html)

## 仍需解决的问题

- **T5。** [方向与顶点稿](orientation.md)推出四角各由一份独占，拉回原型得到两个不同的顶点原像，构成唯一直径对。两处顶角的法线系必须不同。新稿分别处理同向时的[三加一](braid/README.md)、[两加二](pairs/global.md)与另一分支的[相配四循环](twins/matched.md)。相对运动生成的群的闭包须包含整个 $\mathrm{SE}(3)$，见[稠密性](arcs/dense.md)。这些必要条件尚未排除全部放置。
- **T5、T11 和 O13 的进展。** [T5 的直径与独占邻域](research29/T5/README.md)给出进一步必要条件。[T11](research29/T11/README.md)已能覆盖全部边界，但每个有限尺度仍缺正体积。另有二重覆盖。[O13](research29/O13/README.md)排除若干受限模型，包括母体对称群下三个中心原像、每组朝向为子群陪集的情形。早期针对任意 $6+6+1$ 的排除已撤回。
- **保向 T7。** [稠密性](research29/main/T7/README.md)仍允许无限朝向情形。
- **一般可判定性。** [给定凸片数上界时可判定](decidability/bounded.md)，不限定片数时有半判定。另有[离散运动表求解器](decidability/discrete.md)、[实际对称条件](decidability/motion-kernel.md)和[有限商条件](decidability/finite-quotient.md)。关于[正方体 12 份](decidability/cube.md)的不可判定性归约稿额外输入允许区域。普通正方体 12 份直接分层即可。另见[前版四页 PDF 导读](decidability/output/pdf/正多面体全等等分判定性导读.pdf)和[修订说明](decidability/复核.md)。

**共同轴论证的限制。** 截面积方程退化时，两组平移互为相反数，不能据此推出各平移为零。[四面体对棱轴的定理 K](decidability/tetra-axis.md)沿用首版的配对条件。[十二、二十面体的定理 Z](decidability/golden-axis.md)按更正后的假设收录，未对无向轴的全部偶数份作统一断言。

## 快速核查

在仓库根目录运行，使用 Python 3.10 或更新版本，启用断言。下列命令只需标准库。

~~~sh
python3 -B lookup.py T5 T8 T16 O13 O27 D14 D140 I14 I28 I50 I320
python3 -B lookup.py --check
python3 -B audit/coordinates.py
python3 -B audit/ico.py
python3 -B audit/oct_inverse.py
python3 -B decidability/verify.py --local
~~~

[复核指南](REPRODUCE.md)列出程序、证据范围和依赖。[独立检查](audit/README.md)解释如何只用三维坐标检查覆盖。欢迎在 [Issues](https://github.com/yingqi-z20/platonic-dissections/issues) 提供带日期的更早来源、可重建的构造或反例。引用时请注明版本号、母体、份数和所用的假设。
