# 半转余支的远点和一次换位

沿用[三方向篇](triad.md)的记号。以下 $p=(01),s=(23),q=ps$。

## 1. 从 W 看不短于反射像的点

对于 $D$ 中的点 $R=(u,v,X)$ 令 $d_R=|W-R|$。有
$$
       d_R^2\le a^2+u(a+u)+\max(0,fv).
$$
事实上 $pR$ 或 $qR$ 在 $D$，距 $W$ 至多 $a+u$，而两距离平方依次为 $d_R^2+au$ 和 $d_R^2+au-fv$。又 $-a\le u\le a-d_R$，且 $u=-a$ 只能是 $pW$，见[符号判据](../../pairs/v4/split.md)。故
$$
   d_R>a\quad\Longrightarrow\quad -a<u<0,\quad v>0,\quad
                       qR\in D,\quad pR\notin D .
$$
若 $d_R=a,\ R\ne pW$，只多出 $u=0$ 这一个例外。在 $u=0$ 上，$d_R=a$ 意味着 $R-W$ 与 $pW-W$ 的夹角为 $60^\circ$，故这两个方向恰为两条不同锥棱。

## 2. 把反射像搬到占角位置

设 $G$ 把 $D$ 搬到以 $W$ 的像占角的某一份 $H$。$W$ 的像记为 $O$，本组的另一母顶点记为 $O'$。令 $r_1,r_2,r_3$ 依次为[三方向定理](triad.md)按 $e,z,y$ 标出的三条锥棱。本节仅假设 $G$ 把 $r_1$ 送到 $OO'$ 的方向。令 $\sigma$ 交换另一组两个顶点，逐点固定 $OO'$。

若 $\sigma G(pW)\in H$，则必有
$$
                         \sigma G(pW)=G(pW).
$$
确实令 $R=G^{-1}\sigma G(pW)$。有 $d_R=a$，同时
$$
                       |R-pW|=a\,|r-s'|=a k,\qquad k\le\rho<1/3
$$
（$r,s'$ 是第一方向的两个小系数）。若 $R\ne pW$，由 $|R-pW|^2=d_R^2+a u$ 得 $u=a(k^2-1)\in(-a,0)$。因此 $qR\in D$，且 $|W-qR|\le a+u=a k^2$。但 $|pW-qW|=f$，三角不等式给
$$
                       f\le a k(1+k)\le a\rho(1+\rho)<f ,
$$
矛盾。

## 3. 同一假设下另一尖端强制一对标记

记 $C=G Z$。则
$$
              |C-O'|>1,\qquad \sigma C\ne C .
$$
令 $z=\sum_{i=1}^3 z_i r_i,\ U=\sum z_i$。证明 $U+z_1\le A$。由 $A=2e\cdot z\ge (P+\rho)U+P z_1$，已有 $z_1\le0.4/0.81<1/2$。而 $P\ge \sqrt{1-3\rho^2/4}-\rho/2$，$\rho<1/3$ 给 $1-P\le 2\rho/3$，故 $(P+\rho-1)U\ge(1-P)z_1$。由此
$$
   |C-O'|^2=1+m(m-U-z_1)\ \ge\ 1+m(m-A)>1,
$$
末步用 $m\ge a+f$ 和 $f>c$。又 $z_2>z_3$，故 $\sigma C\ne C$。

现在从本组中取 $O=E_0$ 或 $E_2$，相应地 $H=Q$ 或 $qY$。令 $b_0=p,\ b_2=q$ 分别为组内搬运。由[四元轨道](../../pairs/v4/README.md)，$\sigma C$ 在本组两份中，或者 $\sigma C,b_i\sigma C$ 均在 $D$。第一种不可能，因为 $|\sigma C-O'|>1$，而 $|\sigma C-O|=1$ 迫使 $\sigma C=C$ 才能在 $H$。所以第二种成立。此处仅在 $r_1$ 指向伙伴的分支使用这些结论。
