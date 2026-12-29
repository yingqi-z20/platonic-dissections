# 第五份的凸包不能同时含两个组内中点

采用[四元群余支](moving.md)的记号，令 $r=m-X_W,\ \ell=X_W-t$。于是 $r\ge f,\ t\ge c$。本文证明
$$
              P=(0,0,m),\qquad R=(0,0,0)
$$
这两个中点至少一个不属于 $\operatorname{conv}D$。三元组依次为 $u,v,X$。

## 1. 两个中点会把两端分开

反设两中点均在凸包。记
$$
 A=a+c,\quad B=f+g,\quad A^2+B^2+2\ell^2=4,\quad
 S=|Z-pW|=\sqrt{1-ac},\qquad T=|W-qZ|=\sqrt{1-\epsilon ac-fg}.
$$
在 $W$ 处比较 $pW,Z$，在 $Z$ 处比较 $qZ,pW$，得
$$
        A\ge1,\qquad gB+\epsilon c(c-a)\ge b S.
$$
当 $\epsilon=0$ 时还由 $Z$ 处的 $qZ,W$ 得 $B\ge1$。当 $\epsilon=1$ 时 $W$ 处的 $pW,qZ$ 给出 $a-c\ge T>0$。此时 $b<1$，所以
$$
          g<\sqrt{1-c^2}\le\sqrt2 S,\qquad B>b/\sqrt2 .
$$

对任一尖端，设它在 $X$ 方向的坐标为 $x$，另两个坐标的平方和为 $h$。由母体约束 $h\le x^2+(m-x)^2$。因为整个凸包在顶角锥内，从这个尖端看 $P,R$ 的夹角至多 $60^\circ$，故
$$
 2(h-2x(m-x))\ge\sqrt{(h+2x^2)(h+2(m-x)^2)}.
$$
以 $h$ 的上界代入仍成立，因在分子为正时，左边除以右边随 $h$ 递增。置 $y=|2x-m|/m$，平方化简得
$$
                         3y^4-y^2-1\ge0 .
$$
正根给出 $y>7/8$。因此 $x<m/16$ 或 $x>15m/16$。

两个尖端都在低端会有 $A<m/8$。都在高端会有 $B<m/8$，若 $\epsilon=0$ 已矛盾。若 $\epsilon=1$ 则 $|\ell|<m/16$，从而 $A>1.98$，故 $c>0.98$，与 $B>b/\sqrt2$ 矛盾。

若 $W$ 在低端而 $Z$ 在高端，$a,g<m/16$，$A\ge1$ 迫使 $c>a$。所以只能有 $\epsilon=0$。但此时 $b=g$，违反[对称子块的体积界](../../pairs/v4/split.md) $m^3/5\le a^3+b^3$。唯一剩下的情形是
$$
                        r,t<m/16,\qquad \ell>7m/8 .
$$

## 2. 两个方向的不等式相加

从 $W$ 看 $P,qZ$，从 $Z$ 看 $R,pW$。这两次比较分别给出
$$
\begin{aligned}
  2\ell r&\le a(a+(1-2\epsilon)c)+f(f-g)-T\sqrt{a^2+f^2+2r^2},\\
  2\ell t&\le g(g+f)+c(c-a)-S\sqrt{g^2+c^2+2t^2}.
\end{aligned}
$$
两根式分别至少为 $a,g$。再用 $1-T\le\epsilon ac+fg,\ 1-S\le ac$ 和 $a,g<1$，得
$$
             2\ell r\le(1-\epsilon)ac+f^2,\qquad
             2\ell t\le gf+c^2 .
$$
因此 $2\ell(r+t)\le(1+m/16)(r+t)$，这与 $\ell>7m/8,\ m>1$ 矛盾。证毕。

## 3. 对棱覆盖的推论

当 $m\ge2/\sqrt3$ 时，至少有一条组内棱与 $D$ 完全不交。事实上，若 $P$ 不在凸包，对 $E_0E_1$ 除中点外的点，另外一组的两锚点距离都大于 1。因此在各点及其 $p$ 像的邻域内只有 $L,D$，由局部补集和闭性，$D$ 对 $p$ 成对出现。若有接触，中点就在凸包内。若 $R$ 不在凸包，同理改用 $q$。

所以这条棱由本组两份全部覆盖，中点属于两份。对相应原型锥棱，记可达长度集合为 $I\subset[0,1]$，则
$$
             I\cup(m-I)=[0,m],\qquad m/2\in I .
$$
结合[跨组棱结论](moving.md)，至少一端的两条跨组锥棱都含距离 $m/2$ 的点。若它与本篇得到的组内锥棱在同一端，就有三条锥棱在这一距离同时到达。这里没有断言一定在同一端。
