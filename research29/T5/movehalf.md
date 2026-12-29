# 半转的像不能太接近另一端

在[四元群余支](moving.md)中取 $q=ps$。沿用 $W=(a,-f,X_W), Z=(-c,g,t),\ \ell=X_W-t$，距离单位为共同直径。置
$$
 x=(a+c)/2,\quad y=(f+g)/2,\quad h=a-c,\quad k=f-g,
 \qquad S=|Z-pW|,\quad T=|W-qZ|.
$$
证明
$$
                T>\max\left\{\frac{m-1}{4},\,\frac3{40}\right\}.
$$

## 1. 一条必含线段

距离公式及在 $W$ 处比较 $pW$ 与 $Z,qZ$ 分别给出
$$
\begin{aligned}
 x^2+y^2+\ell^2/2&=1,\qquad 4T^2=h^2+k^2+2\ell^2,\\
 S^2&=1-ac=y^2+\ell^2/2+h^2/4,\qquad 1/2\le x,\quad h\ge T>0 .
\end{aligned}
$$
特别地 $S<y+T$。设 $L=\sqrt{3h^2-2\ell^2}$，则 $L\ge|k|$。在 $Z$ 处比较 $qZ,pW$ 得
$$
                 2gy-ch\ge bS,\qquad b=\sqrt{c^2+g^2}.
$$
故 $2g\ge b$，又 $g<\sqrt{1-c^2}\le\sqrt2 S$ 给出 $2y>b/\sqrt2$。

若 $L<2y$，取
$$
 U_\lambda=Z+\lambda(pW-Z),\qquad
       0\le\lambda<1,\quad \lambda S\le(m-1)/2 .
$$
整段都在 $D$ 中。事实上 $Z$ 的完整顶角锥含 $pW$，在对应的母顶点，距顶点为 $r\le(m-1)/2$ 的锥内点，其棱系数和至多 $r\sqrt{3/2}<m-1$。故锚点坐标大于 1，且与伙伴像的距离由三角不等式至少为 $m-2r$，对开半径严格大于 1。由[必含角部引理](../../pairs/mandatory.md)再用闭性即可。

由[轨道条件](../../pairs/v4/README.md)，$pU_\lambda,qU_\lambda$ 至少一个在 $D$。对 $D$ 内任何一点 $J$，从 $W$ 看 $pW,J$ 得
$$
                  3(a-u(J))^2\ge(v(J)+f)^2+2(X(J)-X_W)^2 .
$$
两候选像的 $a-u$ 都为 $(1-\lambda)h$，$X-X_W$ 都为 $-(1-\lambda)\ell$。反射像的 $v+f$ 为 $(1-\lambda)2y$，因 $L<2y$ 不可行。所以必取半转像，得到
$$
                      |k+2\lambda y|\le(1-\lambda)L .           \tag{1}
$$
这条不等式在整个所取区间上成立。若 $(m-1)/2\ge S$，令 $\lambda\to1$ 得 $2f=0$，矛盾。于是可取 $\lambda=(m-1)/(2S)<1$。

## 2. 化简为两项显式界

仍在 $L<2y$ 情形，由柯西不等式
$$
                 L-k\le\sqrt3h+|k|\le 2\sqrt{h^2+k^2}\le4T .
$$
又 $2L\ge L-k$，用 (1) 得
$$
       4T(1-\lambda/2)\ge (L-k)(1-\lambda/2)\ge2\lambda y.
$$
故 $2T\ge\lambda(y+T)>(m-1)/2$。

若 $L\ge 2y$，必有 $T>0.125$。否则 $b\ge\sqrt{x^2+y^2}-T\ge\sqrt{1-T^2}-T>0.86$，而
$$
                  2\sqrt3 T\ge L\ge2y>b/\sqrt2
$$
不可能。由于 $m<3/2$，这也给出第一项界。

最后若 $T\le3/40$，则同样由 $b\ge\sqrt{1-T^2}-T>0.92$ 知 $y\ge g-T\ge b/2-T>0.38$。此时 $x\ge1/2$，$x^2+y^2\ge 1591/1600$。两数均不小于 0.38，所以
$$
       m\ \ge\ \max(a+f,c+g)\ \ge\ x+y
          \ \ge\ 0.38+\sqrt{1591/1600-0.1444}>1.30.
$$
最后一个下界也可将 $(x-0.38)(y-0.38)\ge0$ 展开得到。故 $(m-1)/4>3/40$，矛盾。
