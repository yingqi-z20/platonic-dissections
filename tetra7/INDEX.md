# 正四面体七等分的研究索引

> 本文保留前版的阶段记录。最新范围及后续结果见[续研稿](../research29/main/T7/README.md)。

截至 2026 年 12 月 27 日，以下各项均讨论实心母体，部分是有限个三维闭多面体的并，覆盖母体且内部两两不交。保向指从同一原型到各份的刚体运动均可选为保向等距。下文把母体顶点在相应放置下拉回原型所得的点称为原像。

## 1. 已构造出的七等分

**允许翻面时有解。** [构造和证明](README.md)给出七个放置，每份为闭集且路径连通。从一份中删除任意一维豪斯多夫测度为零的集合后，余集仍路径连通。这里有些路径经过公共棱。内部连通的七等分以及只用保向运动的七等分，这两项加强仍未解决。

在 `tetra7/` 目录执行下列命令。两项只需标准 Python 3。

~~~sh
python3 -B check.py
python3 -B ../verify.py T7-14.json
~~~

[专用程序](check.py)用 [2213 字节的构造表](t7.hex)检查三套整数分割，并检验分带后的 18864 个单元是否能沿面或棱连通。[通用程序](../verify.py)核验[第一套未分带的证书](T7-14.json)，检查 33096 个像。该证书与 [T7.json](../certificates/T7.json) 逐字节相同。两项均已通过。只下载本目录时可单独运行第一项。

## 2. 不限制取向群的必要条件

| 范围 | 结论与证明 |
|---|---|
| 五种母体，允许翻面 | [直径条件](diameter.md)限制一份含母体直径两端点时的份数。七等分时，一份的直径严格小于母体直径。 |
| 正四面体，允许翻面 | [实际位置对称](four_impossible.md)证明七份中至少两份的相对等距保持整个母体。四顶点均独占且原像互异的配置已排除。用到[棱上递推](four_edges.md)、[内含正四面体](large_hull.md)和[局部顶角论证](mother_pair.md)。 |
| 纯保向，存在共享顶点 | [分布表](shared_types.md)说明所有独占顶点必须同源。若四份共享同一顶点，[其余三份不能组成三重旋转轨道](shared_four.md)。若两个顶点各由两份共享，[余下一份和母体棱的正长度接触至多落在一条棱上](shared_pairs.md)。 |
| 纯保向，所有相对旋转保持同一条无向直线方向 | 已排除[七份](axis.md)及[十一、十三、十七份](axis_prime.md)，允许任意实平移。十九和二十三份仅有同余筛选。 |

实际位置对称的证明可独立阅读，不依赖后面的取向群枚举。三条共享顶点限制还使用了下文的取向障碍。

## 3. 特定取向或平移的结果

| 假设 | 可复核结果 |
|---|---|
| 取向为坐标置换，各平移都对准顶点 | [分类](anchors.md)只留下两种置换型，最小分母为 14，两种型均须翻面。另见[此类不能内部连通的证明](../connected/T7-obstruction.md)。 |
| 保持母体无向面法线集合 | [两种符号不能混用](mixed.md)，[保向七等分不可能](oriented.md)，允许任意实平移。网格模型另有[分母界](midpoints.md)、[分母 14](coarsest.md)和[分母 21](nextgrid.md)的分类。 |
| 其他平移条件 | [平移子群的整除性](lattice.md)、[顶点与重心](center.md)和[两组位置](twogroups.md)。 |
| 保向且限于特定有限群 | [包含母体旋转群的正二十面体群](icosa_one.md)及[转过 45 度的立方群](twist_pair.md)均已排除。相关前置论证见[标架](flaggroup.md)、[双轨道](icosa.md)、[顶点](icosa_vertices.md)、[两个原像](icosa_pair.md)和[转轴后的多个原像](twist_many.md)。 |
| 纯保向且四顶点同源 | [相对运动必须在三维保向等距群中稠密](finite_one.md)。 |

## 4. 纯保向且相对旋转生成有限群

**已证必要条件。** 四个母体顶点均独占，原像数恰为二，且三个顶点同源，另一个单独。相对旋转群与母体旋转群的交是三阶群。推导依次见[小取向群的标架方程](smallgroup.md)、[有限取向下的顶点归约](finite_reduce.md)、[三个原像的排除](finite_three.md)、[两个顶点对的平移限制](extra_minor.md)、[不变部分的直径界](orbit_cap.md)和[两个顶点对的排除](finite_pair.md)。最后一项共核验 69912 个配置、531231 个转角区间，无未决分支，见[标准输出](finite_pair.log)。

**三加一型的部分结果。** [一阶平移条件](finite_tangent.md)在 62996 个离散配置中的 46332 个给出进一步限制。[两对相差半转](repeated_half.md)、[四份间的相对旋转均保持三重轴](independent_axis.md)分别有排除证明。[四面体子群](four_a4.md)的五个规范型已排除其中四类。

**未完成。** [三加一型连续转角程序](finite_four.md)在有未决区间时停止。有限取向的总排除、任意取向下的保向问题仍然开放。停止位置和重放说明（探索稿未收录）记录最新未决区间、早期实验、共享顶点分支和程序入口。十一、十三份仅有上述公共轴限制，本目录没有这两题的新构造。

## 5. 计算部分的重放

仍在 `tetra7/` 目录执行。可只运行目标证明同名的脚本或源码，配套的 `.log` 为已有记录。以下列表覆盖已完成结论用到的独立计算，不含未决实验。C++17 程序中有些使用浮点数选择分支，排除时须通过整数核验。不同编译环境的分支顺序和节点数可能不同。各项都是待独立审阅的数学证明或程序辅助证明，未作证明助手形式化。

~~~sh
for name in twogroups icosa icosa_vertices icosa_pair
do
    python3 -B "$name.py" || exit 1
done

for name in anchors midpoints coarsest nextgrid oriented axis_prime \
            icosa_one twist_one twist_pair finite_three \
            extra_minor finite_pair first_order four_a4
do
    c++ -std=c++17 -O3 "$name.cpp" -o "/tmp/t7-$name" || exit 1
    "/tmp/t7-$name" || exit 1
done
~~~

其中 `extra_minor` 和 `finite_pair` 使用同目录下的 [extra_minors.txt](extra_minors.txt)。未完成的连续角度实验未收录。
