# 排除四元群第三个非平凡元素交换两尖端

在[两个搬运分别移动尖端](moving.md)的分支里，已经知道 $p,q$ 均不交换 $W,Z$。还须考虑 $pq$，因为轨道上 $pW$ 与 $qZ$ 可能是同一点。本文证明
$$
                  pW\ne qZ .
$$
因此，加上[先前对反射](exchange.md)和[对半转](half.md)的排除，四元群中没有任何元素能交换两端。

## 1. 接触的两个局部顶角

若 $q=ps$，则 $pq=s$ 不改变 $u$，不能把 $W$ 送到 $Z$。余下 $q=s$。反设 $pW=sZ=H$，则
$$
 W=(a,-g,X),\qquad Z=(-a,g,X),\qquad
 a^2+g^2=1,\qquad m\ge a+g.
$$
以下使用正交单位坐标 $(u/2,v/2,X/\sqrt2)$，尖端处的方向锥记作 $C_W,C_Z$。两锥为完整正四面体顶角，整个 $D$ 在相应平移后的锥内。因 $sW,pZ\notin D$，由[轨道条件](../../pairs/v4/README.md)，靠近 $W$ 的 $D$ 内点经 $p$ 搬入 $D$，靠近 $Z$ 的经 $s$ 搬入 $D$。

**$p C_W$ 和 $s C_Z$ 的内部不交。** 否则在 $H$ 附近取一个同时在两像内部的一般点 $z$，则 $z,pz,sz\in D$。由轨道条件 $psz\in D$。使 $z$ 趋近 $H$ 得 $psH=sW\in D$，矛盾。

作用 $p$ 后，$C_W$ 与 $ps C_Z$ 内部不交，但都有方向 $V=Z-W=(-a,g,0)$。于是 $V$ 在前锥边界，$-V$ 在 $C_Z$ 边界。它们都不能是锥棱，否则两端对齐，见[支撑面引理](../../tetra5/mirror-boundary.md)。故两方向各自处于一个二维面的相对内部。

设 $n$ 是 $C_W$ 该面的向内单位法向。整个 $D$ 在对应半空间内，且支撑面通过 $Z$，所以 $C_Z$ 在该半空间内。$-V$ 在其一个面的相对内部，故这个面的向内单位法向也为 $n$。另一方面，两个沿 $V$ 接触的锥 $C_W,ps C_Z$ 内部不交，故 $ps\,n=-n$。这里可在 $V$ 处取小球，两锥局部都是半球。由此 $n$ 的第三个分量为零，再用 $H$ 所在的半空间确定符号，得
$$
                      n=(-g,-a,0).
$$

## 2. 共面方向约束

令 $k=(0,0,1)$。将 $C_W$ 在支撑面上的两条单位棱写为
$$
       r=V\cos\alpha+k\sin\alpha,\qquad
       t=V\cos\beta-k\sin\beta,\qquad
       \alpha+\beta=\pi/3,\quad \alpha,\beta>0 .
$$
可取反 $k$ 使 $\alpha\ge\beta$，置 $x=\pi/6-\beta$。第三条棱为
$$
      w=\frac{r+t}{3}+\sqrt{2/3}\,n
        =\frac{V\cos x+k\sin x}{\sqrt3}+\sqrt{2/3}\,n .
$$
从 $W$ 指向 $H$ 的单位方向 $e=(-1,0,0)=aV+gn$ 在锥内。其非负分解中 $w$ 的系数必为 $g\sqrt{3/2}$。余向量在 $r,t$ 的平面扇形内，故
$$
       a\ge \frac g{\sqrt2}(\cos x+\sin x\cot\beta)
          =\frac{g}{2\sqrt2\sin\beta}.
$$
在 $Z$ 处互换 $a,g$ 作同一计算。由于 $\beta\le\pi/6$，有 $1/\sqrt2\le a/g\le\sqrt2$。从而 $ag\ge\sqrt2/3$，
$$
            m^3/5\ge (1+2\sqrt2/3)^{3/2}/5>0.54.              \tag{1}
$$

## 3. 对称子块的体积上界

体积以单位边长正四面体的体积为 1。从 $W$ 向 $H$ 的方向与三棱内积的乘积为
$$
 c_p=a^2(\cos^2 x-1/4)(a\cos x+g\sqrt2)/\sqrt3.
$$
置 $\lambda=a/g$，则
$$
 \cos x\ \ge\ C(\lambda)=
 \frac12\sqrt{3(1-1/(8\lambda^2))}+\frac{1}{4\sqrt2\lambda}.
$$
由[对称子块界](../../pairs/v4/split.md)，
$$
 \operatorname{vol}D_p\le\frac{a^3}{4c_p}\le
 U(\lambda)=\frac{\sqrt3\lambda}{4(C(\lambda)^2-1/4)(\lambda C(\lambda)+\sqrt2)}.
$$
同理 $\operatorname{vol}D_q\le U(1/\lambda)$。$C$ 在 $\lambda\ge1/\sqrt2$ 上递减（它是 $\pi/6-\arcsin(1/(2\sqrt2\lambda))$ 的余弦），故 $U$ 递增。

只需检验 $1\le\lambda\le\sqrt2$。每行 $[x_0,x_1]$ 以 $U(x_1)$ 和 $U(1/x_0)$ 估算，两上界均已乘一千并向上取整。

| $x_0$ | $x_1$ | 第一项 | 第二项 | 和 |
|---:|---:|---:|---:|---:|
|1|1.1|269|250|519|
|1.1|1.2|288|232|520|
|1.2|1.3|306|217|523|
|1.3|1.4|323|205|528|
|1.4|1.415|326|194|520|

故 $\operatorname{vol}D\le0.528$，与 (1) 矛盾。运行 python3 -B third.py 可复算[表格](third.log)及 (1) 的有理界，开根用整数平方根下取整。这个论证没有假设 $p$ 或 $s$ 保持整份 $D$。
