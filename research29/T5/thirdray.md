# 半转余支中，若第二条锥棱指向同组伙伴

采用[三方向](triad.md)和[一次换位](quadrant.md)的全部记号。$G$ 把 $W$ 送到 $O=E_i$，$i=0$ 或 2，$H=GD$。组内伙伴为 $O'=b_i O$，组内搬运 $b_0=p,b_2=q$，$\sigma$ 只交换另一组两顶点。$J=G(pW)$。

**定理。** 若 $G$ 把第二根棱 $r_2$ 送到 $OO'$ 方向，则
$$
          \sigma J\notin H\cup b_i H,\qquad
          \sigma J,\ b_i\sigma J\in D .
$$
此外，即使第三棱指向 $OO'$，仍有 $\sigma J\notin b_i H$。

## 1. 三条标量界

沿用 $W$ 处的单位方向 $e,z,y$ 和它们的锥坐标，令 $z_i,y_i$ 指相应的第 $i$ 个**锥系数**，$e$ 的系数仍记 $P,r,s'$。由[前文](triad.md) $\Delta=\ell g/T>1/\sqrt3$。下面用到
$$
\begin{aligned}
   & a(z_3-\ell g+T y_1+c)< fg,\\
   & m>1+ac,\qquad m>1-a^2+ah/T .                              \tag{1}
\end{aligned}
$$
证明使用相同的[四变量条件](order.md)。记 $U_z,U_y$ 为两列系数各自之和。$z_3,y_1$ 都不是最大项，所以不超过 $1/\sqrt3$，且
$$
 U_z\ge z_3/2+\sqrt{1-3z_3^2/4}\ge1+z_3/4 .
$$
第一个不等式将另两系数合并，第二个平方即得。因 $A=2e\cdot z\ge U_z$，
$$
  z_3\le4(A-1),\qquad
  1+T^2-b^2=2T z\cdot y\ge T[1+(1/4+\Delta)z_3].
$$
又 $h/T=2e\cdot y\ge1+0.81 y_1$。

[程序](thirdray.cpp)以这些上界检验 (1) 第一式。还检验第二式或 $c<1/10$，第三式或 $T>9/10$。若 $c<1/10$，则由[三方向篇第 1 节](triad.md)有 $1-a^2\ge acS/(1+S)$，故 $a(1-a)>0.1c>c^2$。由 $fg\ge 1-a^2+ch$ 及 $m\ge a+f$ 得
$$
        m-1-ac>a(1-a)-c^2>0.
$$
若 $T>9/10$，则
$$
   h/T-1=\frac{fg-1+a^2-ch}{T(h+T)} < f-1+a^2 ,
$$
因 $h\ge T$，分母大于 1，分子非负。再次用 $m\ge a+f$ 即得。共 [55,117 盒](thirdray.log)，最深 34，普通优化与未定义行为检测所得结果一样。

## 2. 排除伙伴份

若 $r_j$ 指向伙伴，$j=2,3$，记 $M=2e\cdot r_j$。由[三方向篇第 3 节](triad.md)的投影界，有 $M\le A$ 或 $M\le h/T$，分别对应 $j=2,3$。因 $J$ 是从 $O$ 出发长 $a$ 的点，
$$
         |O'-\sigma J|^2=a^2+m(m-aM)>1
$$
由 (1) 立即得到，故 $\sigma J\notin b_i H$。

## 3. 若第二棱指向伙伴，反射像不能换到第三棱一侧

假定 $\sigma J\in H$。则 $R=G^{-1}\sigma J\in D$，从 $W$ 到 $R$ 的三个系数为 $a(s',r,P)$，$|R-pW|=a(P-s')$。先证 $v(R)<0$。

取三维单位坐标 $(u/2,v/2,X/\sqrt2)$，第二坐标的单位向量为 $(z-T y-ce)/g$。因此
$$
       g(v(R)+f)=a(P-s')\big[z_3-z_1-T(y_3-y_1)+c(P-s')\big].
$$
因 $Ty_3\ge\ell g,\ 0<P-s'\le1$，用 (1) 第一式得 $v(R)<0$。又 $u(R)=a((P-s')^2-1)$，由[远点象限](quadrant.md)只能 $u(R)=0$，即 $P=1,\ e=r_1,\ R=W+a r_3$。

## 4. 锥棱恰好重合时

现在 $e$ 为轴负向单位向量。写 $r_3=(-1/2,\nu/2,\xi/\sqrt2)$，有 $\nu^2+2\xi^2=3$。投影到 $e^\perp$ 后，$r_2,r_3$ 的夹角为 $\theta=\arccos(1/3)$。从 $-X$ 方向向 $+v$ 方向量角。$z,y$ 的投影角分别为
$$
       \arctan\frac{B}{\sqrt2\ell},\qquad
       \arctan\frac{f-g}{\sqrt2\ell}.
$$
两者都在这个扇形中，前者较大。前者更靠近 $r_2$、后者更靠近 $r_3$，因为 $z_2>z_3,\ y_3>y_2$。又 $B>\ell,\ f-g<0.3<\ell$，其中 $f<0.8$ 用了 $m\ge a+f$。由于 $\tan(\theta/2)=1/\sqrt2$，第三棱的投影角在 $(-\theta/2,\theta/2)$ 内，于是 $|\nu|<1,\ \xi<-1$。

$u(R)=0$ 使 $pR=R$。由 $|W-qR|^2=a^2-fv(R)>a^2$ 且 $u(qR)=0$，知 $qR\notin D$。由四元轨道 $qR\in Q\cup pQ$，且它到 $E_0,E_1$ 等距。设 $d_0=m-X_W\ge f$，则
$$
 \begin{aligned}
  4|E_0-qR|^2&=m^2+(f-a\nu)^2+2(d_0-a\xi)^2\\
      &\ge (a+f)^2+3a^2+3f^2-2af(\nu+2\xi)\\
      &>4(a^2+f^2+af)>4 .
 \end{aligned}
$$
末式用 $a+f\ge a+c\ge1>g$ 及 $a^2+fg\ge1+ch$。这与 $qR$ 的归属矛盾。

综上 $\sigma J$ 不在本组，故[四元轨道](../../pairs/v4/README.md)强制 $\sigma J,b_i\sigma J\in D$。
