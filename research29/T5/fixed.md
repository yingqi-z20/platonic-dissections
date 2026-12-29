# 排除反射固定一个尖端

沿用[非正规四元群的分类](../../pairs/v4/README.md)，只研究其中第 2 类。**两行的第 2 类都不可能。** 这个结论与尖端之间的相对扭角无关，允许四个占角位置分成方向不同的两对。下证结合一项五变量实区间检验。

## 1. 几何参数只有三个需要保留

把共同直径改成 1，母棱长 $m$ 满足 $1<m<3/2$，见[直径界](diameter.md)。母体为 $T_m=\{x_i\ge0,\ \sum x_i=m\}$，顶点为 $E_i=m e_i$。记
$$
 u=x_0-x_1,\quad v=x_2-x_3,\quad X=x_0+x_1.
$$
以下位置用 $(u,v,X)$，向量的正交单位坐标则取 $(u/2,v/2,X/\sqrt2)$。令 $p=(01),\,s=(23),\,q=p^\epsilon s$，$\epsilon=0,1$。第五份 $D$ 有唯一直径对 $W,Z$，满足
$$
 pW=W,\quad qW\notin D,\quad qZ\in D,\quad qZ\ne Z.
$$
已知 $p$ 保持 $W$ 的角锥，$qW$ 同属占据 $E_0,E_1$ 的两份，故 $|W-E_i|\le1$ 对 $i=0,1$ 成立。允许 $pZ=Z$。

用 $p,s$ 重标后可写
$$
 W=(0,-f,t+l),\qquad Z=(c,g,t),\quad c\ge0,\quad f,g>0 .
$$
这是因为 $|W-qZ|^2=1+v(W)v(Z)<1$，严格性用到唯一直径对。对 $i=0,1$，按[原稿第 2 节](../../pairs/v4/fixed.md)的展开式，$W_i\ge Z_i$，故 $l\ge c$。另有 $t\ge c,\ m\ge t+l+f$。从 $4|W-E_0|^2=m^2+f^2+2(m-t-l)^2\le4$ 得 $f<1$。写
$$
 b=|qZ-Z|=\sqrt{g^2+\epsilon c^2}<1,\qquad
 2l^2=4-c^2-(f+g)^2,\qquad a=l+f.
$$
这里 $b<1$ 同样由唯一直径对得到，且 $l>0$。在 $Z$ 处取单位向量 $Y=W-Z, R=(qZ-Z)/b$，均在 $Z$ 的正四面体顶角锥中。故
$$
        k=Y\cdot R=(b^2+fg)/(2b)\ge1/2,\qquad b+f\ge1.
$$
最后一式用到了 $g\le b$。后面只需保留 $f,g,c$ 及一条单位棱的两个内积。

## 2. 从固定端平面投影给出的宽度

正交坐标中，$W$ 处三条单位棱可写成
$$
 (0,\omega(\theta)),\quad (\pm1/2,(\sqrt3/2)\omega(\phi)),
 \qquad \omega(\alpha)=(\sin\alpha,-\cos\alpha).
$$
确实 $p$ 固定一条并交换两条。其内积给出 $\theta-\phi=e\gamma$，其中 $e=\pm1,\ \cos\gamma=1/\sqrt3,\ 0<\gamma<\pi/2$，这里角度取同一段上的代表。把到某点的向量在正交坐标中写成 $(U,V,-P)/2$。若它在该锥内，平面投影须在两方向之间，且
$$
          \sqrt2|U|\ \le\ e(P\sin\theta-V\cos\theta).               \tag{1}
$$
这是因为右边在固定棱上为零，在两条被交换的棱上为 $\sqrt2|U|$。

称 $Z$ 和 $qZ$ 中满足 $v=-eg$ 的一点为参照点，令
$$
         F=f-eg,\qquad C=\sqrt{3(2l^2+F^2)} .
$$
其投影角为 $\alpha_0=\arctan(F/(\sqrt2 l))$。若待测点的 $P=\sqrt2 X'>0$，且 $e(Vl-FX')\ge0$，投影角沿 $e$ 的方向在参照点之后。此时可以把 (1) 中的 $\theta$ 换成更宽松的 $\alpha_0+e\gamma$。确实待测点的投影角到固定棱的有向开度只会增大，且增大后也至多 $\gamma$。两个投影的第三分量均为负，故可用同一反正切分支比较。代入并约去正因子得
$$
       C|U|\ \le\ e\left[X'(F+2el)-V(l-eF)\right].                \tag{2}
$$
对 $Z,qZ$ 中另一点有 $X'=l,\ V=f+eg,\ |U|=c$，即
$$
       \Delta=2l^2+f^2-g^2-2lg\ \ge Cc.                          \tag{3}
$$
还可用 $4g\le7l$ 排除一个退化极限。事实上
$$
 f^2-g^2\le (2-f-g)(f+g)
       =(2l^2+c^2)(f+g)/(2+f+g)\le 3l^2/2
$$
并且 $l>0,\Delta\ge0$。

## 3. 只取另一端的一条棱

对 $Y,R$ 各选一条内积最大的 $Z$ 处单位棱，若有并列任选。在其余棱中取一条 $z$。令 $h=Y\cdot z,\ j=R\cdot z$。则
$$
 \frac12\le h,j\le\frac{\sqrt3}2,\qquad
 A=h+\sqrt{(1-h^2)/3},\quad B=j+\sqrt{(1-j^2)/3},
 \qquad AB+(2h-A)(2j-B)\le2k .                                  \tag{4}
$$

证明上界只要注意，$z$ 与为 $Y$ 所选的单位棱之和长 $\sqrt3$，在 $Y$ 上的投影至少为 $2h$，对 $R$ 亦然。设 $Y$ 在三条单位棱基下的非负系数为 $y_i$，和为 $H\ge1$，末项对应 $z$。则 $y_3=2h-H$，所以
$$
     2-H^2=\sum y_i^2\le(2h-H)^2+4(H-h)^2 .
$$
解得 $H\ge A$。同理 $R$ 的系数和 $J\ge B$。取内积时只保留第三项及和的乘积，得 $2k\ge HJ+(2h-H)(2j-J)$。右边分别对 $H,J$ 单调递增，可以代入下界，得到 (4)。

为恢复这条棱，取正交基
$$
 R=(-\epsilon c,-g,0)/b,\quad E=(g,-\epsilon c,0)/b,\quad (0,0,1).
$$
在这组基下 $Y=(k,w,L)$，其中 $L=l/\sqrt2$。若 $\epsilon=0$ 则 $w=-c/2$，否则 $w=cf/(2b)$。令 $D_0=1-k^2>0$，可得
$$
 \begin{aligned}
 H_0&=\pm\sqrt{D_0-h^2-j^2+2khj},\\
 n&=((h-kj)w+H_0 L)/D_0,\qquad x=((h-kj)L-H_0 w)/D_0,\\
 u'&=(gn-\epsilon cj)/b,\qquad v'=(-gj-\epsilon cn)/b.
 \end{aligned}
$$
这是从 $z=jR+nE+(0,0,x)$、$wn+Lx=h-kj,\ n^2+x^2=1-j^2$ 解出。$(u',v',x)$ 是 $z$ 的正交坐标。

## 4. 母体和另一个像的限制

两端都对应重复原像，故 $Z+\tau z\in D$ 对 $0\le\tau\le(m-1)/2$ 成立，见[必含角部](../../pairs/mandatory.md)。在最远点检查母体的第 0、1 坐标，得
$$
       \sqrt2 x\pm 2u'+2(t\pm c)/(m-1)\ge0 .
$$
已知 $t\le m-a$。只在 $a-c>1$ 时继续使用下式，此时 $2(m-a\pm c)/(m-1)$ 随 $m$ 递增。故取 $m=3/2$ 作放宽，有
$$
       \sqrt2 x+4(3/2-a)\ge |2u'+4c|.                            \tag{5}
$$

再取
$$
 \lambda=\frac12\min\{a+c-1,\sqrt{3a^2+g^2}-2\}.
$$
程序只在 $\lambda>0$ 时继续。由 $m\ge a+c,\ m-t\ge a$ 可知
$$
 \lambda\le(m-1)/2,\qquad
 \min_{i=0,1}|Z-E_i|=\tfrac12\sqrt{(m-c)^2+g^2+2(m-t)^2}\ge1+\lambda.
$$
因此 $\tau<\lambda$ 时，$Z+\tau z$ 及其整个四元群轨道都离 $E_0,E_1$ 超过 1。这些点附近没有第一组，按[轨道条件](../../pairs/v4/README.md)必有 $q(Z+\tau z)\in D$。由闭性可取到 $\lambda$。所以 $Z+\lambda z$ 与其 $q$ 像都在 $W$ 处角锥中。

用 (2) 检查前者（$e=1$）或后者（$e=-1$），此时
$$
       X'=l-\sqrt2\lambda x,\quad V=f+e(g+2\lambda v'),\quad
       |U|=|c+2\lambda u'|.                                       \tag{6}
$$
只有验证了 $X'>0$ 和 $e(Vl-FX')\ge0$ 才用 (2) 排除。对 $e$ 的两种可能都须排除，且各自还要考虑 $H_0$ 的两个符号。

## 5. 区间核验

[fixed.cpp](fixed.cpp) 从 $f,g\in[0,1],c\in[0,3/4]$ 开始，后者由 $m\ge l+c+f,\ l\ge c$ 得到。先按第 1、2 节检查，初步使用 (3) 时取 $F^2$ 较小的 $(f-g)^2$。直到能检查 $a-c>1,\lambda>0$ 等前置条件，再加上 $h,j$ 的 (4) 所给两闭区间。之后使用 (4)、根号合法性、(5)、(3) 和 (2)(6)。每次未判定时等分当前参数中整数宽度最大的一项，公共分点保留在两个闭盒中。任何未判定的停止情形都直接报错。

区间使用[定点头文件](range.hpp)，单位 $2^{-26}$，乘法临时量为有符号 128 位。[开根头文件](roots.hpp)中浮点仅给初猜，随后整数平方比较直到确定正确下取整。平方根对输入的非负部分取包围。固定端程序不调用线性规划部分。用 sh check.sh 在本地带未定义行为检测复算，见[最后两行](check.log)。$\epsilon=0,1$ 分别检查 79355、79917 个盒，最深均为 33 次二分，未决均为零。每行五类终止叶计数之和的两倍减一为总盒数。

至此排除本分支，未使用任何一份的连通性或切割面数上界。
