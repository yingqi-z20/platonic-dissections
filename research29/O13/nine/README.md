# 三个 24 阶群中的 9+3+1

这是一个必要条件，没有得到整组排除。沿用[混合覆盖](../mixed/README.md)的三个群 $H$ 和记号，$A,B,C\subset H$ 的大小依次为 $9,3,1$，对应三种不同的预平移。

取母体中的均匀一般点，三组标签数满足
$$
             9x+3y+z=24,\qquad
             \mathbb E x=\mathbb E y=\mathbb E z=24/13.
$$
于是 $x\le2$ 且 $z\equiv0\pmod 3$。由 $x\le1+\mathbf1_{x=2}$ 及 $z\ge3\mathbf1_{z>0}$ 得
$$
     \Pr[x=2]\ge11/13,\qquad \Pr[z>0]\le8/13.
$$
所以至少有 $3/13$ 的体积对应 $x=2,z=0$，此时 $y=2$。特别是必有一个精确分拆
$$
                   H=A\sqcup Ah\sqcup Bu\sqcup Bv .
$$
这里把两个九元块之一的标签用全体共同右移化为恒等元。对给定 $A$，可先枚举与它不相交的 $Ah$，再看六元补集能否分成两个 $B$ 的右移。这一条件与具体位移无关。

[shapes.hpp](shapes.hpp)、[vertex.cpp](vertex.cpp)、[pieces.hpp](pieces.hpp)、[run.py](run.py) 是未完成的试验草稿。收尾时未启动该枚举，没有将这些程序用于任何排除结论。
