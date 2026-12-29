# 在一端远离尖点的点与另一端的高度

这些不等式也适用于本项目其余三加一、两加二情形。设原型为 $Q$，$A=e_0$，另一尖点 $B=(w,x,y,z)$，$d=|AB|$，$m=1-w$，$L=m+\min(x,y,z)$。取另一个位置 $U=gQ$，$gB=E=e_3$，$C=gA$。只要求两位置都在母体内，且尖点角锥、直径满足本题条件。

## 1. 远点到另一端的二次式

设 $P\in U$，$r=|EP|,\ u=|CP|$。则
$$
                F_r(u):=u^2-Lu+d^2-r^2\ge0.                 \tag{1}
$$
事实上令 $g^{-1}P=(1-\sum q_i,q_1,q_2,q_3)$，由 $q_i\ge0$ 及 $u\le\sum q_i$，
$$
 r^2=d^2+u^2-\sum_{i=1}^3(m+B_i)q_i\le d^2+u^2-Lu.
$$

* 若在 $0\le t\le d$ 有 $F_r(t)<0$ 且 $F_r(d)<0$，则 $u<t$，因二次式在两端之间凸。
* 若 $U$ 有两个距 $E$ 同为 $r$ 的点，相互距离 $t$，则 $t\le d$ 且 $F_r(t),F_r(d)$ 至少一项非负。否则二点离 $C$ 都不到 $t$，但从 $C$ 看它们夹角至多 $60^\circ$，距离不能达到 $t$。

## 2. 三个已知棱点给出的高度下界

设 $P_i=A+l_i(e_i-A)\in Q$，$l_i>0$，记
$$
  \lambda_i=B_i/l_i,\quad H=\sum_i\lambda_i-1>0,
  \qquad r_i=|B-P_i|,\qquad S_C=1-C_3 .
$$
用到的三个 $l_i$ 都不超过 $1/2$ 时，$H>0$ 由 $\sum B_i\ge d>2/3$ 自动满足。由仿射等式
$$
    E=\sum\lambda_i gP_i-H C
$$
对前三个坐标求和，并用其和不小于到 $E$ 的距离，得到
$$
                    H S_C\ge\sum_i\lambda_i r_i.              \tag{2}
$$
任何 $M\ge S_C$ 必须满足 $M+\sum_i\lambda_i(r_i-M)\le0$。

总能取 $M=1$。若第 1 节已推出 $|CP|<t$，还可取
$$
                  M=1-P_3+\tfrac54 t ,
$$
此处 $P_3$ 代表所测点 $P$ 的第 3 坐标。单个重心坐标的梯度长 $\sqrt{3/2}<5/4$。在 $(6,12)$ 行中，[旧稿第 2、3 节](../../tetra5/transpositions.md)保证有底面置换像 $P=hY\in U$，故 $r=|EY|,\ P_3=Y_3$，无需知道 $g$。第 1 节另可用于 $B$ 的底面置换像，这时 $d^2-r^2=z-w$。

## 3. 利用两个标记方向之间的角度提高下界

这里不要求 $l_i$ 相同。置 $R_i=gP_i$，$s_i=1-(R_i)_3$，$r_i=|ER_i|$。若 $r_i r_j>0$，令 $\phi_{ij}$ 是从 $E$ 看这两点的夹角（弧度）。有
$$
  e_i+e_j\ge F(\phi_{ij}),\qquad
  e_i=\frac{s_i}{r_i}-1\ge0,\qquad
  F(\phi)=\cos\phi+\frac{\sin\phi}{\sqrt3}-1.                \tag{3}
$$
本节 $e_i$ 仅表示相对增量。$F$ 在 $[0,\pi/3]$ 对称于 $\pi/6$，且在内部为正。式 (3) 只需知道相应边长，因为
$$
        2r_i r_j\cos\phi_{ij}=r_i^2+r_j^2-(l_i^2+l_j^2-l_i l_j).
$$

**证明。** 对正四面体角锥内任一单位向量 $v=\sum q_i u_i$，其中 $u_i$ 是三条单位棱、$q_i\ge0$，设最近一条是 $u_k$，夹角为 $\theta$。置 $s=\sum q_i$。由沿该棱以及向其正交补的投影
$$
   \cos\theta=q_k+\tfrac12\sum_{i\ne k}q_i,\qquad
   \sin\theta\le\tfrac{\sqrt3}2\sum_{i\ne k}q_i.
$$
于是 $s-1\ge F(\theta)$。当 $\theta\ge\pi/6$ 时还有 $1=\sum q_i\langle v,u_i\rangle\le s\cos\theta$，所以 $s-1\ge 2/\sqrt3-1=F(\pi/6)$。

对两标记方向分别取其最近棱。若最近棱相同，则 $\phi_{ij}$ 不超过两个近棱角之和。若不同，则 $\pi/3-\phi_{ij}$ 不超过该和。因此两个近棱角各截顶于 $\pi/6$ 后，其和仍不小于 $\delta=\min(\phi_{ij},\pi/3-\phi_{ij})$。将两角进一步减小至和为 $\delta$，利用 $F$ 在 $[0,\pi/6]$ 递增且凹、$F(0)=0$，两个函数值之和至少为 $F(\delta)=F(\phi_{ij})$。这证明 (3)。

由 $H S_C=\sum\lambda_i s_i$，式 (2) 可加强为
$$
         H S_C\ge\sum_i \lambda_i r_i+\sum_{i<j}w_{ij}F(\phi_{ij}),       \tag{4}
$$
其中任取非负数 $w_{ij}$，只要每个下标用掉的总权重不超过 $\lambda_i r_i$。距离为零的下标不用。一个简单选择是先给一对最小的可用权重，即两端可用量之较小者。此时至少一个端点已用尽，余下两对照此办理，再将不同次序得到的下界取大。用区间计算时可直接取各 $\lambda_i r_i$ 的下界作为初始可用量。$F$ 作为余弦的函数在 $[1/2,1]$ 上凹，区间下界可取两端值的较小者。

## 4. 与体积上界联用

记 $S_B=1-B_0$，$c_i$ 为 $C$ 的三个底面坐标。[双锥体积界](../../triple/bounds.md)给出
$$
     \sqrt{\prod_{i=1}^3(S_B+B_i)}+\sqrt{\prod_{i=1}^3(S_C+c_i)}
         \le \sqrt{40}\,d^3.
$$
第一项根号内恰为 $3S_B^3-S_B d^2+B_1 B_2 B_3$，因三个两两乘积之和为 $S_B^2-d^2$。舍去最后乘积后仍为递增函数（$S_B\ge d$）。第二项同理。因此只掌握一个尖点的三坐标，也可用 (2) 或 (4) 推出另一尖点的高度下界代入体积式。
