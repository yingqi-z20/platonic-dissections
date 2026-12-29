# 第二棱指向伙伴时，只剩一种排列

只讨论 $(6,7)$，用[三方向篇](triad.md)和[换位篇](thirdray.md)的记号。共同直径为 1，母棱长为 $m$。设 $G$ 把 $W$ 送到 $O=E_i$，其中 $i=0,2$，且 $r_2$ 被送到同组伙伴方向。

**结论。** 必有 $i=0$，从 $E_0$ 看，$G$ 的线性部分把 $r_1,r_2,r_3$ 依次送到通向 $E_2,E_1,E_3$ 的单位方向。这里只排除四种排列中的三种，尚未排除这个余项，也未假定第二棱必指向伙伴。

## 1. 成对标记

令
$$
 \begin{aligned}
  \alpha&=A-1,\quad\lambda=h/T-1,\quad d=m-X_W,\quad D_0=\max(0,\ell-h),\\
  \gamma&=1-P,\quad \rho=r+s',\quad
  d_1=2r+s'-\gamma,\quad d_2=r+2s'-\gamma,\\
  D_1&=m-a(1+d_1),\qquad D_2=a(P-s'),\qquad Y=a(P+s').
 \end{aligned}
$$
由 $X_W\ge\max(a,c+\ell)$ 知 $m\ge a+d+D_0,\ d\ge f$。由[三方向篇第 3 节](triad.md)有 $d_1\le\alpha,d_2\le\lambda$。因此 $D_1\ge f+D_0-a\alpha>0$，用到 $\alpha<c<f$。另有 $D_2>0$。

记 $Q_0=0.19$。把 $P=\sqrt{1-3\rho^2/4+rs'}-\rho/2$ 有理化，利用 $\rho<1/3$ 得
$$
 \gamma\le\min(Q_0,\rho/2+0.39\rho^2),\qquad
 \rho\le R=\min\left\{\frac13,\frac{\alpha+\lambda}{1.73},
                     \frac{\alpha+\lambda+2Q_0}{3}\right\}.
$$
最后一项用 $3\rho=d_1+d_2+2\gamma$。置 $E=0.78R^2$，则
$$
   3r+s'\le 2\alpha+E,\qquad
   \gamma+s'\le\lambda+E,\qquad
   2r\le\min(2R,(4\alpha+2E)/3).
$$

记 $J=G(pW)$。由[换位篇](thirdray.md)，$\sigma J,b_i\sigma J$ 必须同在第五份 $D$ 中。按 $u,v,X$ 记这对点。$i=0$ 时 $\sigma=s,\ b_i=p$，$i=2$ 时 $\sigma=p,\ b_i=ps$。由 $J$ 的三个棱系数为 $a(P,r,s')$ 得表。

| $i$ | $G r_1$ 指向 | 两个点 | 本文 |
|---|---|---|---|
| 0 | $E_3$ | $(\pm D_1,D_2,m-Y)$ | 排除 |
| 0 | $E_2$ | $(\pm D_1,-D_2,m-Y)$ | 未决 |
| 2 | $E_1$ | $(D_2,D_1,Y),(-D_2,-D_1,Y)$ | 排除 |
| 2 | $E_0$ | $(-D_2,D_1,Y),(D_2,-D_1,Y)$ | 排除 |

## 2. 在 W 处比较

任意 $(u,v,X)\in D$ 都满足
$$
           \sqrt3(a-u)\ge\sqrt{(f+v)^2+2(X_W-X)^2}
$$
因为从 $W$ 看它和 $pW$ 的夹角至多 $60^\circ$。

表中第一行取 $u=D_1$。用右边的下界 $(f+D_2+2Y-2d)/\sqrt3$ 得
$$
 0\le 3(a-D_1)-f-D_2-2Y+2d
       \le 2a(3r+s')-2f-3D_0.
$$
只取右边的下界 $f+D_2$，还得到
$$
            0\le \sqrt3(aA-f-D_0)-f-a(1-\lambda-E).
$$
故以下两式至少一条成立就排除第一行。
$$
  a(2\alpha+E)<f+1.5D_0,\qquad
  \sqrt3(aA-f-D_0)< f+a(1-\lambda-E).                   \tag{1}
$$

第三行取 $u=D_2,v=D_1$，则 $\sqrt3 a(\gamma+s')\ge f+D_1\ge 2f-a\alpha$。只需验证
$$
                   a\big(\alpha+\sqrt3(\lambda+E)\big)<2f .       \tag{2}
$$

## 3. 在 Z 处比较

第四行必须考虑半转同时翻转 $u,v$ 的符号。取 $(-D_2,D_1,Y)$，令 $k_0=D_2-c,\ v_*=g-D_1$，则从 $Z$ 看它和 $qZ$ 有
$$
     2(gv_*-ck_0)\ge b\sqrt{k_0^2+v_*^2+2(Y-t)^2}
                    \ge b(k_0+v_*+2(Y-t))/2 .
$$
注意 $t\le m-\max(g,\ell+f)$，$Y=m-D_1-2ar$，所以
$$
 Y-t\ge v_*+\zeta-2ar,\quad \zeta=\max(0,\ell+f-g),\qquad
 v_*\le v_0=g-f-D_0+a\alpha .
$$
记 $C_0=4c+b$。若 $4g\ge3b$，则必须有
$$
       0\le (4g-3b)v_0-C_0 h-2b\zeta
                    +a\{C_0(\gamma+s')+4br\}.
$$
括号内量有两个上界。记 $J_0=\max(0,3b-4c)$。
$$
 \begin{aligned}
 H_1&=C_0(\lambda+E)+2b\min(2R,(4\alpha+2E)/3),\\
 H_2&=C_0Q_0+\min\{(C_0+J_0)R,\ \max(0,C_0-J_0)R+J_0(\alpha+Q_0)\}.
 \end{aligned}
$$
第二个上界来自 $C_0(\gamma+\rho)+J_0r$，分别用 $r\le\rho$ 和 $r\le\alpha+Q_0-\rho$。所以排除第四行只需
$$
      4g\ge3b,\qquad
      (4g-3b)v_0-C_0h-2b\zeta+a\min(H_1,H_2)<0.                 \tag{3}
$$

## 4. 四变量检验与小参数

[程序](forced.cpp)沿用[次序篇](order.md)的参数和必要条件，把 $-\ell$ 限在 $[-1,-3/8]$，$B\ge1$。用 [定点区间](range.hpp)及[整数校正根式](roots.hpp)。第 1 至 5 类是原有排除，第 6 类只接受 $f\le1/32$，其余盒必须通过 (2)、(3) 及 (1) 中至少一式。程序计算第一种 (3) 时使用 $h-a(\lambda+E)=a(1-\lambda-E)-c$。共 [145,063 个盒](forced.log)，最深 46，未决为零。可用 sh more.sh 核对。本次复核将第四行独立检验，原先仅用 $W$ 处夹角的 63,031 盒未覆盖第四行，不采用其计数。

余证第 6 类。设 $\xi=1-a,\ \beta=B-1,\ \delta=1-\ell$。由 $0<\xi\le c<f\le1/32$ 有 $a,g\ge31/32,\ h\ge15/16,\ S>0.98,\ T^2\ge15/16,\ \ell>0.96$。由[三方向篇](triad.md)的 $1-a^2\ge acS/(1+S)$ 与 $fg\ge1-a^2+ch$，可得
$$
 \xi\ge0.23c,\quad f>1.38c,\quad \alpha\le0.77c,\qquad
 \lambda=\frac{fg-1+a^2-ch}{T(h+T)}\le0.54f .
$$
于是 $R\le0.76 f,\ E\le0.015f$，(2) 成立。又由 $1-b^2\ge T(1-T)=T(ac+fg)/(1+T)$ 及直径式，
$$
 1-g\ge0.23(c+f),\quad \beta\le0.77f-0.23c,\qquad
 \delta\le0.53(\alpha+\beta).
$$
若 $f\ge1.7c$，有 $a(2\alpha+E)\le1.54c+0.015 f<f$。否则 $D_0\ge c+\xi-\delta>0.24c$，同样得到 (1) 第一式。

最后 $4g>3b$，$v_0>0$，$K=a(1-\lambda-E)-c>0.91$。把 (3) 第二式左边以 $H_1$ 估计再除以 $b$，用 $g\le b\le1$，得上界
$$
 \begin{aligned}
 &g-f+a\alpha-(1+4c)K-2(\ell+f-g)+2a(4\alpha+2E)/3\\
 &\le -3(1-g)-3f+2\delta+\xi+c+\lambda+7E/3+11\alpha/3-3.64c\\
 &\le -0.69(c+f)-3f+1.06(0.77c+0.77f)
        +\xi+c+0.54f+0.035f+11(c-\xi)/3-3.64c<0 .
 \end{aligned}
$$
这就完成全部小参数的证明。
