# 两个换位，排除 $X_0$ 严格最大

继续用[方向归约](bottom.md)的记号。这里完成该分支，不再需要新的程序。

**定理。** 在三加一行 $(6,12)$ 中，若 $X$ 是第五份较靠近底面的尖端，则 $X_0$ 不能严格大于 $X_1,X_2$。此处为 $E=e_3,\ \alpha=(01),\ \beta=(02)$ 的标号。

## 1. 三个标记点

反设严格最大。[方向归约](bottom.md)给出 $b=c$ 且 $l=3$。令
$$
 u=x-b,\quad k=b/u,\quad \lambda=d/u.
$$
由 $x>d>u$ 及[薄层](../../tetra5/slab.md)式 (1)，
$$
             \tfrac34+4k+6k^2\le\lambda^2<(1+k)^2,
             \qquad 0<k<1/10,\quad 1<\lambda<11/10.
 \tag{1}
$$
这里 $1-e=u+3b$。

由[两个换位](../../tetra5/transpositions.md)第 6 节，$Q$ 在从 $e_0$ 朝 $e_1,e_2$ 的两棱上均含有距 $e_0$ 为 $u$ 的点。取 $i\in\{1,2\}$ 使 $B_i$ 较小，令
$$
 C=gA,\qquad P=g\big((1-u)e_0+u e_i\big),\qquad E=gB.
$$
三点全部在 $U=gQ$。把长度都除以 $u$，以 $E$ 为原点，用底面三坐标表示向量，即取 $a=(C_0,C_1,C_2)/u,\ w=(P_0,P_1,P_2)/u$。此时二倍内积为三坐标的通常点积加上两坐标和的乘积。写 $s=\sum a_j,\ m=\min a_j,\ p=|w|$。有
$$
 |a|=\lambda,\quad |a-w|=1,\qquad
 p^2=\lambda^2-\rho-B_i/u,\qquad \rho=(1-B_0)/u-1 .
$$
因 $1-B_0=x-Y_0\in[d,x]$，有 $\lambda-1\le\rho\le k$，又 $B_i/u\le (1+\rho)/2$，故
$$
           \lambda^2-1 <p^2\le\lambda^2-\lambda+1 .
 \tag{2}
$$

## 2. 轨道强制的坐标和下界

先证以下二者之一成立。

* 三个 $C_j$（$j=0,1,2$）均不小于 $b$。
* 三个 $C_j$ 的最大值至少出现两次。

在 $C$ 的六点轨道里，除 $C$ 外的各个不同点到 $E$ 的距离仍为 $d$，因此不可能在 $U$。由[轨道标记](../../tetra5/transpositions.md)第 1 节，存在一个三元组
$$
        Z,\ (01)Z,\ (02)Z
$$
全在 $U\cup D$，其中 $Z$ 是 $C$ 的底面坐标置换像。若至少两个底面坐标小于 $b$，整个轨道避开 $D$，三元组只能三点都为 $C$，故三个坐标相等。若只有一个小于 $b$，三元组中有两项将这个小坐标放在第 1 或第 2 位，也只能都为 $C$。两项的第 0 坐标正好分别是其余的两个数，故它们相等，并为最大值。这里三元组即使有重复点也按三项计数。

在第一种情形，$m\ge k$。由三坐标非负且各不小于 $k$，得
$$
 \lambda^2\le \tfrac12\big(s^2+(s-2k)^2+2k^2\big),
 \qquad s+m\ge 2k+\sqrt{\lambda^2-2k^2} .
$$
这给出 $s+m>\lambda+1.8k>\lambda+1.65(\lambda-1)$，因 $\lambda-\sqrt{\lambda^2-2k^2}<2k^2$。在第二种情形，每个坐标至多为 $s/2$，则 $\lambda^2\le3s^2/4$，故
$$
 s+m\ge 2\lambda/\sqrt3>1.15\lambda\ge\lambda+1.65(\lambda-1),
$$
最后一步用了 $\lambda\le11/10$。因此两种情形共有的结论是
$$
                  s+m>\lambda+1.65(\lambda-1).
 \tag{3}
$$

## 3. 与余弦定理冲突

因 $w$ 坐标非负，其坐标和不小于 $p$，从而
$$
        \lambda^2+p^2-1=2\langle a,w\rangle\ge (s+m)p .
$$
但是函数 $t+(\lambda^2-1)/t$ 在 $t>\sqrt{\lambda^2-1}$ 上单调递增。取 $q=\sqrt{\lambda^2-\lambda+1}\ge1$，由 (1)、(2) 得
$$
 s+m\le q+(\lambda^2-1)/q
 \le 1+\tfrac{\lambda}{2}(\lambda-1)+(\lambda+1)(\lambda-1)
 \le \lambda+1.65(\lambda-1).
$$
与 (3) 矛盾。定理得证。
