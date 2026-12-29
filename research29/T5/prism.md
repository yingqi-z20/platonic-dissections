# 在斜截四棱锥内指定一个尖点

沿用[容纳问题](inscribe.md)的度量。三坐标记为 $(x,z,y)$，沿同一正四面体角锥的三条单位棱取值。此处长度平方为
$$
        F(x,z,y)=x^2+z^2+y^2+xz+zy+xy.
$$
令
$$
    S_L=\{x,z,y\ge0,\quad x+2y/3\le L,\quad z+2y/3\le L\}.
$$

**引理。** 当 $L\le69/64$ 时，不可能在 $S_L$ 中放入棱长 1 的正四面体，使它有一个顶点 $P$ 满足
$$
     |P|\ge4/3,\qquad P_y\ge1/2,\qquad
     -P\in\operatorname{cone}\{\text{由 }P\text{ 发出的三条棱}\}.
$$
增加了关于 $P$ 的条件，因而可把[无指定顶点情形](inscribe.md)的截距 1 提高到 $69/64$。没有断言这个常数最优。

## 1. 有限检验

取 $L=69/64$。把三棱的方向记为 $V_i$，由交换两条棱可只看保向旋转。令 $V_0=0$。用[旋转盒](rotbox.md)第 1、2 节的符号和统一误差 $5\rho/2$，对 $i=1,2,3$ 取
$$
 V_{ij}=\tfrac14 n_j\cdot R(n_i-n_0),\qquad
 U_{ij}=\tfrac14(n_j-n_0)\cdot R n_i,\qquad 1\le j\le3 .
$$
$U$ 在上述坐标下把 $P$ 还原为三棱的系数，故 $U P\le0$。这里不调用另一个问题所用的锥向约束。

令
$$
\begin{aligned}
 r&=\max_i(-V_{i1}),\quad s=\max_i(-V_{i2}),\quad
 t=\max(1/2,\max_i(-V_{i3})),\\
 A&=\min_i(L-V_{i1}-2V_{i3}/3),\quad
 B=\min_i(L-V_{i2}-2V_{i3}/3),\\
 t'&=\tfrac32\min(A-r,B-s).
\end{aligned}
$$
这些极值都包括 $i=0$。四个顶点都在 $S_L$ 迫使
$$
    r\le P_x\le A-2t/3,\qquad
    s\le P_z\le B-2t/3,\qquad t\le P_y\le t'.
$$
若区间为空或某个 $(U P)_i$ 下界为正即排除。再用
$$
          |P|^2\le F(A-2P_y/3,B-2P_y/3,P_y).
$$
右侧对 $P_y$ 凸，故只需检验放宽区间的两端，具体用 $t$ 的下界、$t'$ 的上界分别计算。二者上界均低于 $16/9$ 即排除。

[程序](prism.cpp)对四图按最长边二分，所有比较保留等号所需的分支。以 $2^{-26}$ 为单位的外包、整数校正平方根见[说明](rotbox.md)。[日志](prism.log)共 88,770 个节点，最深 31。三类排除分别为 35,095、2,993、6,299 个叶子，合计 44,387，符合四棵满二叉树。可由 more.sh 复算。

## 2. 在两换位行上强迫一段连续距离

取 $a<b<c,\ X=fB$。沿用[已知尖点的宽度](anchorwidth.md)的记号。对 $U$ 的三个底面坐标依次选作 $x,z,y$，原点是 $E$。若可证
$$
  U\subseteq S_L,\qquad
    \tfrac{64}{69} L\le s\le\tfrac12,\qquad C_y\ge s/2,
$$
则 $U\cup D$ 在三条 $E e_i$ 上都含离 $E$ 从 $1/2$ 到 $1-s$ 的**整个闭段**。

事实上 $A,M_{01},M_{02}\in Q$。若从 $A$ 朝 $E$ 走至少 $s$ 的任何一点也在 $Q$，则 $\operatorname{conv} U$ 内含棱长 $s$ 的正四面体，以 $C=gA$ 为一顶点，三棱生成的角锥包含 $E=gB$。这里用的是各线段的凸包，毋需 $Q$ 或 $U$ 凸。由于 $|EC|=d>2/3$，关于 $E$ 放大 $1/s$ 倍后即与引理矛盾。故三条棱上对应底角占角份均缺席，非相邻份至多孤立接触，余下由闭性推出。实际上结论也覆盖距 $E$ 小于 $1/2$ 的部分。

证包含只需要两条线性约束。写 $\xi=(x,z,y)$，$\psi=fg^{-1}$ 的棱向为 $v_x,v_z,v_y$。在 $U$ 上有 $\xi\ge0,\ \sum\xi_i\le1$ 及 $X_g+\sum_i v_i[g]\xi_i\ge0$。故对任意 $\lambda\ge0$，
$$
 x+\tfrac23 y\le\lambda X_g+
       \max(0,1+\lambda v_x[g],\lambda v_z[g],2/3+\lambda v_y[g]).
$$
换 $x,z$ 得另一式。对 $g$ 和若干正乘子取已证上界的最小值即可。
