# 两个换位，严格最大时的第五份只能保持高度方向

沿用[两个换位](../../tetra5/transpositions.md)第 4 至 6 节和[薄层](../../tetra5/slab.md)。取 $A=e_0,\ E=e_3,\ B\in Q,\ gB=E$。假设 $X$ 为第五份 $D$ 距底面较近的尖端，且 $X_0$ 严格大于 $X_1,X_2$。已知
$$
 X=(x,b,c,e),\quad 0<b\le c,\quad x>d>2/3,\qquad
 fz=X+\sigma(z-e_0),\quad D=fQ,\quad Y=fB,
$$
其中 $\sigma$ 为固定 0 的置换，记 $(j,k,l)=(\sigma^{-1}(1),\sigma^{-1}(2),\sigma^{-1}(3))$。

**命题。此时 $l=3$，故 $b=c$，且 $\sigma$ 为恒等或 $(12)$。**

## 1. 长度归一化

设 $h=Y_0,\ S=1-B_0=x-h$，有 $0\le h<b$。记
$$
 r=(b-h)/S,\quad s=(c-h)/S,\qquad
 y=B_j/S,\quad z=B_k/S,\quad M=y+z,\quad t=B_l/S=1-M .
$$
因 $S\ge d>2/3$，有 $0<r\le s,\ r+s<1/2$。直径满足
$$
 D_*^2=d^2/S^2=1-M+M^2-yz>(1-r)^2,
 \tag{1}
$$
其中用到 $d>x-b$。

由 $|EY|\le d$ 得到
$$
 (x+b+c) B_l\ \ge\ (x+b+c)(b+c)-bc+xh+b B_j+c B_k .
$$
置 $\mu=b/x,\ \nu=c/x$。用 $b B_j+c B_k\ge b(x-h-B_l)$ 代入得
$$
 t\ge B_l/x \ \ge\
 \mu+\nu+\frac{\mu(1-\mu-2\nu)}{1+2\mu+\nu}
 \ \ge\ \frac{3\mu(1+\mu)}{1+3\mu}
 \ \ge\ \frac{3r(1+r)}{1+3r}.
 \tag{2}
$$
倒数第二步因中间表达式对 $\nu$ 导数为 $1-3\mu(1+\mu)/(1+2\mu+\nu)^2>0$，可令 $\nu=\mu$。最后一步由 $\mu\ge r$ 与单调性。特别地 $t>r$。

## 2. 若 $l\ne3$，则 $M\ge r$

反设 $M<r$。下标 $j,k$ 中一个为 3，另一个为底面下标 $i$。于是 $B_3,B_i<b-h$，而 $B_0=1-x+h\ge b+c$，$B_l> b-h$。由于
$$
 |EB|^2-d^2=B_0-B_3>0,
$$
前三坐标置换群 $H$ 的整个 $B$ 轨道都避开 $U=gQ$。整个轨道也必避开 $D$。否则用[六点轨道标记](../../tetra5/transpositions.md)第 1 节，在 $B$ 的轨道中至少有一个三元组 $P h'B$ 全落在 $D$，其中 $P=\{I,(01),(02)\}$。这三点中总有一点的第 1 或第 2 坐标等于 $B_i<b$，违反 $D\subset\{z_1\ge b,z_2\ge c\}$。

于是 $Q$ 在 $B$ 附近与 $(12)Q$ 相同。事实上一般六点轨道在没有 $U,D$ 时，$Q$ 所取的两个点相差 $(12)$，可从 $Q$ 内点逼近 $B$。故 $(12)B$ 在 $Q$，距 $A$ 为 $d$，且因 $B_l>B_i$ 而异于 $B$，违反唯一直径对。

## 3. 从 $B$ 看两条标记棱，必有 $M<r$

继续设 $l\ne3$。把 $A$ 平移至原点，所有距离除以 $S$。写 $a_i=e_i-e_0$，则 $B$ 的位置向量变为 $y a_j+z a_k+t a_l$。由[两个换位第 6 节](../../tetra5/transpositions.md)，$Q$ 含有两点
$$
 J=(1-r)a_j,\qquad L=(1-R)a_l,\qquad
 R=\begin{cases}r&k=3,\\s&j=3.\end{cases}
$$
第二点利用了底面棱点可以在两条底棱之间移植。总有 $r\le R\le1/4$。事实上 $r<1/4$，若 $j=3,\ b<c$ 则由[薄层界](../../tetra5/slab.md)的式 (1) 有
$$
 S^2\ge d^2\ge \tfrac34(x+c)^2,\qquad
 s\le (x+c)/S-1\le 2/\sqrt3-1<1/4 .
$$
以下把 $B$ 视为缩放后的位置。令
$$
 \begin{aligned}
 F&=|L-B|^2=R^2-RM+M^2-yz,\\
 G&=|J-B|^2=1-r+r^2-M+M^2-yz-(1-r)y,\\
 H_0&=2(L-B)\cdot(J-B)=R(1+r)-(1+R)M-(1-r)y+2M^2-2yz.
 \end{aligned}
$$
因 $L,J$ 到 $A$ 的距离小于 $D_*$，均异于 $B$。从 $B$ 看二者的夹角至多 $60^\circ$，故
$$
                     H_0\ge\sqrt{FG}>0 .                   \tag{3}
$$

假定 $M\ge r$。当 $M\le1/8$，用 $yz\le M^2/4$ 得 $\sqrt F\ge R-M/2$，向 $e_j-e_l$ 投影得 $\sqrt G\ge 1-(r+M+y)/2>0$。故即使第一下界为负，也有
$$
 \begin{aligned}
 H_0-\sqrt{FG}
 &\le \tfrac32Rr-\tfrac12(1+R)M-(1-r-R/2)y
              +2M^2-2yz-M(r+M+y)/4\\
 &\le (R-1/2)M+7M^2/4<0 .
 \end{aligned}
$$
另一方面 $M\ge7/8$ 时，$t\le1/8$，由 (2) 先得 $r\le1/16$，再得 $t\ge(51/19)r$。则 $Mt>2r$，与 (1) 矛盾。

其余闭盒
$$
 0\le r\le R\le 1/4,\qquad 1/8\le M\le7/8,\qquad r\le M,\quad 0\le y\le M
$$
由[整数检验](bottom.py)排除。各坐标区间端点皆为 $2^{-16}$ 的整数倍，取最长边二分，两子盒保留公共边界。式 (1) 用 $M(1-M)+y(M-y)\le r(2-r)$ 的较弱形式，式 (2) 用右端的单调性。对式 (3) 先取 $H_0$ 上界，非正即排除。否则用 $F,G$ 的非负下界与其平方比较。$M(1-M)$ 上下界由端点与 $1/2$ 给出，$M^2-yz$ 的下界可加强到 $3M^2/4$。其余均按乘积或和逐项取界。全程无浮点数，若留下未判盒则显式报错。[运行记录](bottom.log)共 5,511 盒，未判数为零。

这与第 2 节矛盾，故 $l=3$。此时 $b=c$ 由[两个换位第 6 节](../../tetra5/transpositions.md)给出。尚未在此篇排除 $l=3$ 或 $X_0$ 非严格最大的情形。
