# 可完整重建的 48 种等分

索引列出 98 条构造记录。按每行选用的有限构造分类，23 种内部路径连通，8 种删去任意一维零测集仍路径连通，5 种保证闭集路径连通，12 种未要求连通。这是对表中构造的分类，同一份数仍可能有更强的构造。

包括 [4454aa 的四张表](certificates/4454aa/README.md)，按母体与份数去重。23 种内部路径连通的有限构造均有保向方案，T16 同时保留前版的镜像实例。每行展示一套构造能同时保证的连通性与取向，末列也列出同一份数下的其他数据。这些保证适用于按证明完成分带等步骤后的原型。表中的“允许反向”仅描述所选构造。用到的零测度指一维豪斯多夫测度。

这张表只计有完整有限数据的三种母体。无穷族、其他母体及限制性证明见[研究目录](README.md)。复核方法见[复现指南](REPRODUCE.md)。

| 母体 | 份数 | 连通性 | 取向 | 对应说明 | 该份数的全部索引数据 |
|---|---:|---|---|---|---|
| 正四面体 | 7 | 删去一维零测集仍路径连通 | 允许反向 | [三套原型分带](tetra7/README.md) | [三套原型分带](tetra7/t7.hex) · [整数胞分带](certificates/T7.json) |
| 正四面体 | 8 | 内部路径连通 | 只需保向 | [保向坐标](research29/main/T8/README.md) | [保向坐标](research29/main/T8/coordinates.json) · [顶点平移](research29/main/vertices/examples/T8.json) |
| 正四面体 | 9 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/T9.json) · [整数胞分带](certificates/T9.json) |
| 正四面体 | 10 | 删去一维零测集仍路径连通 | 允许反向 | [整数胞分带](certificates/README.md) | [整数胞分带](certificates/T10.json) |
| 正四面体 | 14 | 删去一维零测集仍路径连通 | 允许反向 | [整数胞分带](certificates/README.md) | [整数胞分带](certificates/T14.json) |
| 正四面体 | 15 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/T15.json) · [整数胞分带](certificates/T15.json) |
| 正四面体 | 16 | 内部路径连通 | 只需保向 | [五套匹配表](research29/main/T16/connected.md) | [五套匹配表](research29/main/T16/数据.md) · [三套旗铺法](connected/mixed/T16.json) · [整数胞分带](certificates/T16.json) · [4454aa 的小型证书](certificates/4454aa/T16.json) |
| 正四面体 | 18 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/T18.json) · [整数胞分带](certificates/T18.json) · [三连杆](unbounded/k3.json) · [翻倍](connected/doubled/T18.json) |
| 正四面体 | 20 | 删去一维零测集仍路径连通 | 允许反向 | [整数胞分带](certificates/README.md) | [整数胞分带](certificates/T20.json) |
| 正四面体 | 24 | 未要求连通 | 只需保向 | [顶点平移](research29/main/vertices/even.md) | [顶点平移](research29/main/vertices/examples/T24.json) |
| 正四面体 | 28 | 未要求连通 | 允许反向 | [顶点平移](research29/main/vertices/even.md) | [顶点平移](research29/main/vertices/examples/T28.json) |
| 正四面体 | 30 | 闭集路径连通 | 允许反向 | [整数胞分带](certificates/README.md) | [整数胞分带](certificates/T30.json) · [翻倍](connected/doubled/T30.json) |
| 正四面体 | 32 | 删去一维零测集仍路径连通 | 允许反向 | [整数胞分带](certificates/README.md) | [整数胞分带](certificates/T32.json) |
| 正四面体 | 36 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/T36.json) · [整数胞分带](certificates/T36.json) · [顶点平移](research29/main/vertices/examples/T36.json) · [翻倍](connected/doubled/T36.json) |
| 正四面体 | 48 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/T48.json) · [整数胞分带](certificates/T48.json) · [4454aa 的小型证书](certificates/4454aa/T48.json) · [顶点平移](research29/main/vertices/examples/T48.json) |
| 正四面体 | 60 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/T60.json) · [基础原型](connected/candidates/T60_c0.json) · [顶点平移](research29/main/vertices/examples/T60.json) |
| 正四面体 | 72 | 未要求连通 | 允许反向 | [翻倍](connected/README.md) | [翻倍](connected/doubled/T72.json) · [顶点平移](research29/main/vertices/examples/T72.json) |
| 正四面体 | 96 | 未要求连通 | 允许反向 | [翻倍](connected/README.md) | [翻倍](connected/doubled/T96.json) |
| 正四面体 | 120 | 未要求连通 | 允许反向 | [翻倍](connected/README.md) | [翻倍](connected/doubled/T120.json) |
| 正八面体 | 5 | 内部路径连通 | 只需保向 | [六套原型分带](five/README.md) | [六套原型分带](five/seed5.z) · [奇数构造](octa5/octa5connected.json) |
| 正八面体 | 7 | 闭集路径连通 | 允许反向 | [奇数构造](octa5/正八面体七等分.md) | [奇数构造](octa5/octa7short.json) |
| 正八面体 | 9 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/O9.json) · [整数胞分带](certificates/O9.json) · [奇数构造](octa5/octa9.json) |
| 正八面体 | 10 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/O10.json) · [整数胞分带](certificates/O10.json) · [基础原型](connected/candidates/O10_d.json) |
| 正八面体 | 11 | 闭集路径连通 | 只需保向 | [三张位表](eleven/README.md) | [三张位表](eleven/sets.z) · [奇数构造](octa5/octa11.json) |
| 正八面体 | 14 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/O14.json) · [整数胞分带](certificates/O14.json) |
| 正八面体 | 15 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/O15.json) · [整数胞分带](certificates/O15.json) · [奇数构造](octa5/octa15star.json) |
| 正八面体 | 18 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/O18.json) · [整数胞分带](certificates/O18.json) · [翻倍](connected/doubled/O18.json) |
| 正八面体 | 20 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/O20.json) · [整数胞分带](certificates/O20.json) · [翻倍](connected/doubled/O20.json) |
| 正八面体 | 21 | 闭集路径连通 | 允许反向 | [奇数构造](octa5/正八面体二十一等分.md) | [奇数构造](octa5/octa21.json) |
| 正八面体 | 22 | 闭集路径连通 | 允许反向 | [正旗与中心反演](eleven/double.md) | [正旗与中心反演](eleven/sets.z) |
| 正八面体 | 27 | 内部路径连通 | 只需保向 | [九套分星与分带](connected/O27.md) | [九套分星与分带](connected/O27.json) · [分星](octa5/octa27.json) |
| 正八面体 | 28 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/O28.json) · [整数胞分带](certificates/O28.json) · [翻倍](connected/doubled/O28.json) |
| 正八面体 | 30 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/O30.json) · [整数胞分带](certificates/O30.json) · [翻倍](connected/doubled/O30.json) |
| 正八面体 | 32 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/O32.json) · [整数胞分带](certificates/O32.json) · [4454aa 的小型证书](certificates/4454aa/O32.json) |
| 正八面体 | 36 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/O36.json) · [整数胞分带](certificates/O36.json) · [翻倍](connected/doubled/O36.json) |
| 正八面体 | 40 | 删去一维零测集仍路径连通 | 允许反向 | [整数胞分带](certificates/README.md) | [整数胞分带](certificates/O40.json) · [翻倍](connected/doubled/O40.json) |
| 正八面体 | 51 | 未要求连通 | 允许反向 | [分星](octa5/正八面体五十一等分.md) | [分星](octa5/octa51.json) |
| 正八面体 | 56 | 未要求连通 | 允许反向 | [翻倍](connected/README.md) | [翻倍](connected/doubled/O56.json) |
| 正八面体 | 60 | 删去一维零测集仍路径连通 | 允许反向 | [整数胞分带](certificates/README.md) | [整数胞分带](certificates/O60.json) · [翻倍](connected/doubled/O60.json) |
| 正八面体 | 64 | 删去一维零测集仍路径连通 | 允许反向 | [整数胞分带](certificates/README.md) | [整数胞分带](certificates/O64.json) · [翻倍](connected/doubled/O64.json) |
| 正八面体 | 72 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/O72.json) · [整数胞分带](certificates/O72.json) · [翻倍](connected/doubled/O72.json) |
| 正八面体 | 96 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/O96.json) · [整数胞分带](certificates/O96.json) · [4454aa 的小型证书](certificates/4454aa/O96.json) |
| 正八面体 | 120 | 内部路径连通 | 只需保向 | [保向分带](connected/README.md) | [保向分带](connected/proofs/O120.json) · [基础原型](connected/candidates/O120_c0.json) |
| 正八面体 | 144 | 未要求连通 | 允许反向 | [翻倍](connected/README.md) | [翻倍](connected/doubled/O144.json) |
| 正八面体 | 192 | 未要求连通 | 允许反向 | [翻倍](connected/README.md) | [翻倍](connected/doubled/O192.json) |
| 正八面体 | 240 | 未要求连通 | 允许反向 | [翻倍](connected/README.md) | [翻倍](connected/doubled/O240.json) |
| 正二十面体 | 14 | 未要求连通 | 只需保向 | [黄金比坐标](research29/D14/ico/README.md) | [黄金比坐标](research29/D14/ico/I14.json.z) |
| 正二十面体 | 28 | 未要求连通 | 允许反向 | [黄金比坐标](research29/D14/ico/README.md) | [黄金比坐标](research29/D14/ico/I28.json.z) |

本表由 [catalog.py](catalog.py) 按文件内容中的母体和份数生成。标注取向时，程序同时计入坐标置换奇偶性和中心反演的符号。完整证书与核验器的对应关系以各证明为准。
