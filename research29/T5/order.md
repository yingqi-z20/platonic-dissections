# 半转余支的尖端次序

仍在 $q=ps$ 的[两个搬运分别移动一端](moving.md)情形。用[线段限制](movehalf.md)中的记号。共同直径为 1，则
$$
                        \ell=X_W-t>3/8.
$$
这个结论不要求预先指定 $W$ 送到哪一组顶点。

## 1. 一个四变量不等式组

反设 $\ell\le3/8$。取四个实参数
$$
  A=2x,\qquad j=-\ell,\qquad u=(h+j)/2,\qquad v=(j-k)/2 .
$$
这里 $u,v$ 是本篇参数，区别于原来的点坐标函数。记 $B=2y=\sqrt{4-2j^2-A^2}$，则
$$
 \begin{aligned}
  h&=2u-j,\quad k=j-2v,\\
  a&=x-j/2+u,\qquad c=x+j/2-u,\\
  g&=y-j/2+v,\qquad f=y+j/2-v.
 \end{aligned}
$$
由 $t\ge c,\ t-j\ge a$ 及 $m-t\ge g,\ m-t+j\ge f$，
$$
                m\ge x+y+|u|+|v|.
$$
故 $1\le A\le2,\ -3/8\le j\le3/2,\ -1\le u,v\le1$。还有
$$
 0<a,c,g<1,\quad 0<f<3/2,\quad h>0,\quad g+c,\ a+f<3/2.
$$

测试 $b^2=c^2+g^2<1,\ B\sqrt2\ge b$，同时用以下两式求交：
$$
 S^2=1-ac=y^2+j^2/2+h^2/4,\qquad
 T^2=1-ac-gf=(h^2+k^2+2j^2)/4.
$$
两数严格为正。角锥给出
$$
 \begin{aligned}
 aA+S&\le2,           &gB+cA&\ge b,&\quad gB-ch&\ge bS,\\
 1+T^2-b^2&=xh+yk+j^2\ge T, &&& h&\ge T .
 \end{aligned}
$$
第一行都是在 $Z$ 处比较，分别取 $W,pW$ 及 $qZ,W$ 和 $qZ,pW$。第二行在 $W$ 处取 $Z,qZ$ 和 $pW,qZ$。

最后 $L=\sqrt{3h^2-2j^2}$ 应为实数。若 $L<B$，由[必含线段的不等式 (1)](movehalf.md)，必须有
$$
                       2S(L-k)\ \ge\ (m-1)(B+L).
$$
在此直接使用距尖端 $(m-1)/2$ 的球帽，保留这一带方向的不等式。

## 2. 闭区间核验

[order.cpp](order.cpp) 对上面的初始盒二分最长轴。每条不等式只在向外包围的整个盒违反时才排除。触发最后一条必须先有 $L$ 的上界严格小于 $B$ 的下界。母棱 $m$ 只需下界，程序使用 $[1,3/2]$ 与上一节下界的公共部分。算术见[定点区间](range.hpp)和[平方根](roots.hpp)，单位 $2^{-26}$，开根以整数平方比较确认。覆盖不完整会直接中止。

~~~sh
mkdir -p work
c++ -std=c++17 -Wall -Wextra -O3 -fsanitize=undefined -fno-sanitize-recover=all order.cpp -o work/order
./work/order
~~~

[运行结果](order.log)有 59,107 个盒，最深 43 次二分，未决为零。五类排除分别对应参数范围、距离、角度、$L$ 的实数性、必含线段。故反设不成立。

## 3. 上界和一条完全空出的棱

因 $h\ge T$，有 $3h^2\ge 2\ell^2$，故 $h>0.3$，$c<0.7$。令 $w=\sqrt{1-c^2}$，则 $w+S>\sqrt{0.51}+\sqrt{0.3}>1.26$。由 $g<w,\ b/g\ge1/w$ 及 $gB-ch\ge bS$ 得
$$
       B\ \ge\ \frac{S+ch}{w}
        =1+\frac{ch}{w}\left(1-\frac1{w+S}\right)>1+0.06c .
$$
这里 $w^2-S^2=ch$。由 $A\ge1$ 和 $A^2+B^2+2\ell^2=4$ 得 $\ell<1$。

再考虑第一组的中点 $P=(0,0,m)$。若它在 $\operatorname{conv}D$，由[中点计算第 2 节](centers.md)，只用 $P$ 与 $qZ$ 在 $W$ 处的角度比较，即得
$$
                       2\ell r\le f^2,\qquad r=m-X_W\ge f.
$$
故 $f\ge2\ell>3/4$。但 $P,pW$ 在 $W$ 处的比较给出 $3a^2\ge f^2+2r^2$，所以 $a\ge f$。于是 $m\ge a+f>3/2$，矛盾。

在 $E_0E_1$ 上，$p,q$ 有相同的作用。若 $D$ 与此棱有任何接触，则由轨道条件必有交换后的点也属于 $D$，从而 $P$ 在凸包内。因此
$$
                        D\cap E_0E_1=\varnothing
$$
对这一行的**全部母棱长**均成立。结合[跨组棱结论](moving.md)，第一组两顶点对应的原像必各沿三条锥棱含长 $m-1$ 的棱段。事实上，对于距顶点小于 $m-1$ 的棱点，另三个顶点位置均严格缺席，跨组棱的有限个例外由闭性补全。
