---
{
  "title": "机器人运动学入门（一）：坐标系与旋转矩阵",
  "summary": "从坐标轴之间的投影理解旋转矩阵，统一右手系和三个基本旋转的符号，分清向量旋转与坐标变换，再用固定轴和自身轴两套写法把欧拉角讲清楚。",
  "kind": "笔记",
  "tags": ["机器人运动学入门", "坐标系", "旋转矩阵", "欧拉角"],
  "example": false
}
---

这是机器人运动学入门系列的第一篇。运动学里绕来绕去就两件事：刚体在哪，朝哪。位置好写，三个坐标；姿态难，得先说清楚相对谁、怎么量。欧拉角、轴角、四元数其实都在回答同一个问题，旋转矩阵是其中最基础的一种，也是另外几种换算时的落脚点。

## 1 位置、姿态与坐标系

先约定两个坐标系：$\{A\}$ 是参考系，固定不动；$\{B\}$ 固连在刚体上，跟着刚体一起转。

位置用原点坐标表示，姿态用坐标轴的朝向表示。这篇先只看姿态，讨论坐标变换时假设两个原点重合；原点不重合的情况要补一个平移项，第三节末尾会提一句。

记号统一成这样：

| 记号 | 含义 |
| --- | --- |
| ${}^{A}\mathbf p$ | 向量在坐标系 $A$ 里的列坐标 |
| ${}^{B}\mathbf p$ | 同一个向量在坐标系 $B$ 里的列坐标 |
| ${}^{A}R_B$ | $B$ 相对 $A$ 的姿态，也用来把 $B$ 坐标换成 $A$ 坐标 |

这篇一律用右手坐标系和列向量。基本旋转的正方向按右手定则：拇指指向轴的正方向，四指弯曲的方向就是角度增大的方向。这条不写清楚，后面的正负号就对不上。

## 2 旋转矩阵的每一列是什么

把 $B$ 的三根单位轴，分别用 $A$ 的坐标写出来，按 $x$、$y$、$z$ 的顺序并排：

$$
{}^{A}R_B =
\begin{bmatrix}
{}^{A}\hat{\mathbf x}_B & {}^{A}\hat{\mathbf y}_B & {}^{A}\hat{\mathbf z}_B
\end{bmatrix}.
$$

第一列不是什么随意的三个数，是 $B$ 的 $x$ 轴在 $A$ 里的方向。第二列、第三列分别是 $y$ 轴和 $z$ 轴。所以看旋转矩阵要先竖着读：一列一根轴。

每个元素也能写成两根单位轴的点积，也就是夹角的余弦：

$$
{}^{A}R_B =
\begin{bmatrix}
\hat{\mathbf x}_A\cdot\hat{\mathbf x}_B & \hat{\mathbf x}_A\cdot\hat{\mathbf y}_B & \hat{\mathbf x}_A\cdot\hat{\mathbf z}_B \\
\hat{\mathbf y}_A\cdot\hat{\mathbf x}_B & \hat{\mathbf y}_A\cdot\hat{\mathbf y}_B & \hat{\mathbf y}_A\cdot\hat{\mathbf z}_B \\
\hat{\mathbf z}_A\cdot\hat{\mathbf x}_B & \hat{\mathbf z}_A\cdot\hat{\mathbf y}_B & \hat{\mathbf z}_A\cdot\hat{\mathbf z}_B
\end{bmatrix}.
$$

这也是它叫「方向余弦矩阵」的原因。点积的两根轴要先统一到同一套坐标里表示，否则算出来没有意义。上面这个写法，行取 $A$ 的轴，列取 $B$ 的轴。反过来看，$R$ 的第 $i$ 行就是 $A$ 的第 $i$ 根轴在 $B$ 里的坐标，行和列是一对互逆的读法。

## 3 同一个向量，两套坐标

设一个向量在 $B$ 里的三个分量是 $p_x^B$、$p_y^B$、$p_z^B$。按定义，它就是沿 $B$ 三根轴的线性组合。把每根轴换成在 $A$ 里的表示，再提出系数，正好是矩阵乘法：

$$
{}^{A}\mathbf p
= {}^{A}\hat{\mathbf x}_B\,p_x^B
+ {}^{A}\hat{\mathbf y}_B\,p_y^B
+ {}^{A}\hat{\mathbf z}_B\,p_z^B
= {}^{A}R_B\,{}^{B}\mathbf p.
$$

向量本身没动，动的是描述它的那把尺子。这个式子管的是坐标换算，不是把箭头扳一个角度，第六节会把这两件事分开说。

如果 $\mathbf p$ 是空间点的位置，两个原点又不重合，还要补上 $B$ 原点在 $A$ 中的位置：

$$
{}^{A}\mathbf p = {}^{A}R_B\,{}^{B}\mathbf p + {}^{A}\mathbf t_B.
$$

方向向量、速度这类自由向量换系时不加平移项。加不加，取决于这个量是不是挂在某个点上。

## 4 三个基本旋转矩阵

下面三个矩阵的共同约定：在一套固定的右手系里，把向量绕对应的轴主动转 $\theta$，转完还在同一套坐标里表示。$\theta$ 的正方向按右手定则。

### 绕 $x$ 轴

$$
R_x(\theta) =
\begin{bmatrix}
1 & 0 & 0 \\
0 & \cos\theta & -\sin\theta \\
0 & \sin\theta & \cos\theta
\end{bmatrix}.
$$

$x$ 分量不变，$y$、$z$ 在垂直于 $x$ 的平面里转。转 $90^\circ$ 时，正 $y$ 方向落到正 $z$ 方向。

### 绕 $y$ 轴

$$
R_y(\theta) =
\begin{bmatrix}
\cos\theta & 0 & \sin\theta \\
0 & 1 & 0 \\
-\sin\theta & 0 & \cos\theta
\end{bmatrix}.
$$

$y$ 分量不变。转 $90^\circ$ 时，正 $z$ 方向落到正 $x$ 方向，正 $x$ 方向落到负 $z$ 方向。

$R_y$ 的两个正弦项和另外两个矩阵反着，这是最容易抄错的地方。要么记住「绕 $y$ 转，$z$ 往 $x$ 走」，要么把 $90^\circ$ 代进去验一遍。看到别人的 $R_y$ 符号相反，先看他用的是主动旋转还是绕轴转坐标系，别急着改公式。

### 绕 $z$ 轴

$$
R_z(\theta) =
\begin{bmatrix}
\cos\theta & -\sin\theta & 0 \\
\sin\theta & \cos\theta & 0 \\
0 & 0 & 1
\end{bmatrix}.
$$

$z$ 分量不变，转 $90^\circ$ 时正 $x$ 落到正 $y$。平面移动机器人调朝向用的就是这个，底盘转多少度，和这里的 $\theta$ 是同一个量。

## 5 绕 $z$ 轴转 90°，算一遍

设 $B$ 一开始和 $A$ 完全重合，然后绕 $A$ 的正 $z$ 轴转 $90^\circ$。转完：

- $B$ 的 $x$ 轴指向 $A$ 的正 $y$；
- $B$ 的 $y$ 轴指向 $A$ 的负 $x$；
- 两套的 $z$ 轴同向。

按列摆出来：

$$
{}^{A}R_B = R_z\!\left(\frac{\pi}{2}\right)
=
\begin{bmatrix}
0 & -1 & 0 \\
1 & 0 & 0 \\
0 & 0 & 1
\end{bmatrix}.
$$

拿一个点验一下。有个点沿 $B$ 的 $x$ 轴走了 1 个单位，在 $B$ 里是 $(1,0,0)^{\mathsf T}$。换到 $A$：

$$
{}^{A}\mathbf p =
{}^{A}R_B
\begin{bmatrix}1\\0\\0\end{bmatrix}
=
\begin{bmatrix}0\\1\\0\end{bmatrix}.
$$

结果和「$B$ 的 $x$ 轴指向 $A$ 的 $y$ 轴」对得上。拿不准矩阵里哪个位置带负号时，就做一遍这个 $90^\circ$ 检查，比背矩阵快。

顺手用 numpy 对一遍：

```python
import numpy as np

R = np.array([[0, -1, 0],
              [1, 0, 0],
              [0, 0, 1]])
R @ np.array([1, 0, 0])           # array([0, 1, 0])
np.allclose(R.T @ R, np.eye(3))   # True
np.linalg.det(R)                  # 1.0
```

`@` 才是矩阵乘法，`*` 是逐元素相乘，两个都不报错，结果却完全不同。

## 6 向量真的转了，还是只换了坐标

同一个 $R$ 可以出现在三个地方，意思并不一样：

- 写在姿态里，$R$ 表示 $B$ 相对 $A$ 的朝向；
- 写在换系公式里，$R$ 把 $B$ 里的坐标换算成 $A$ 里的坐标；
- 写在向量左边，$R$ 把 $A$ 里的一根箭头真的转过去。

前两个是同一个式子的两种读法，第三个是另一件事。拿 $R_z(90^\circ)$ 试一下最清楚。

坐标系不动，把向量 $(1,0,0)^{\mathsf T}$ 左乘 $R$，得到 $(0,1,0)^{\mathsf T}$。箭头从 $x$ 转到了 $y$，这是主动旋转。

换成坐标系：$B$ 从和 $A$ 重合的位置绕 $z$ 轴转 $+90^\circ$，空间里那个不动的点 $(1,0,0)^{\mathsf T}$ 在 $B$ 里的坐标是

$$
{}^{B}\mathbf p = R_z(-90^\circ)\,{}^{A}\mathbf p = (0,-1,0)^{\mathsf T}.
$$

轴往正方向转，坐标反而往负方向走，被动变换和主动旋转差的那个转置就是这么来的。

分清楚的办法是先问一句：转的是箭头，还是尺子。转箭头用 $R$，换尺子用 $R^{-1}=R^{\mathsf T}$，符号就不会乱。

## 7 正交性、求逆与连续换系

$R$ 的三列是三条互相垂直的单位向量，所以

$$
R^{\mathsf T}R = I,\qquad \det R = 1,\qquad R^{-1} = R^{\mathsf T}.
$$

$\det R=1$ 这条不能漏。等于 $-1$ 是镜像，右手系被翻成左手系，刚体转不出这种姿态。

旋转矩阵有 9 个元素，6 个约束（3 条长度为 1，3 对互相垂直），独立的只有 3 个，正好对应三个转角。后面讲欧拉角、轴角、四元数，本质上都是在给这 3 个自由度换一种参数化。

从 $B$ 换到 $A$ 用 $R$，从 $A$ 换回 $B$ 直接转置：

$$
{}^{B}R_A = ({}^{A}R_B)^{\mathsf T},\qquad
{}^{B}\mathbf p = ({}^{A}R_B)^{\mathsf T}\,{}^{A}\mathbf p.
$$

连续换系就一路乘过去。有 $C$ 到 $B$、$B$ 到 $A$ 两段，那么

$$
{}^{A}\mathbf p = {}^{A}R_B\,{}^{B}R_C\,{}^{C}\mathbf p,
\qquad {}^{A}R_C = {}^{A}R_B\,{}^{B}R_C.
$$

顺序不能换。先绕 $x$ 转 $90^\circ$ 再绕 $z$ 转 $90^\circ$，和先绕 $z$ 再绕 $x$，结果不一样：

$$
R_z(90^\circ)R_x(90^\circ) =
\begin{bmatrix}0&0&1\\1&0&0\\0&1&0\end{bmatrix}
$$

$$
R_x(90^\circ)R_z(90^\circ) =
\begin{bmatrix}0&-1&0\\0&0&-1\\1&0&0\end{bmatrix}
$$

不是算错了，旋转本来就不满足交换律。对列向量来说，最右边的矩阵最先作用，一串相乘要从右往左读。第 9 节讲欧拉角时还会碰到这个问题，到时要交代清楚每一步绕的是固定轴还是随刚体跑的轴。

## 8 容易错的几处

1. 坐标系是右手系还是左手系？这篇一律用右手系。
2. 列向量左乘，还是行向量右乘？这里是列向量，$R$ 都写在左边。
3. 转的是向量，还是坐标系？主动和被动差一个转置。
4. $R_y$ 的两个正弦项最容易抄反，把 $90^\circ$ 代进去验。
5. 换的是自由向量还是空间点？点还要看原点重不重合、要不要加平移。
6. 代码里的角度用弧度，$90^\circ$ 写成 `np.pi / 2`，别直接写 90。

## 9 欧拉角：用三个角描述姿态

旋转矩阵有 9 个数，读起来费劲。欧拉角换个思路：定好一个转轴顺序，转三次，用三个角把姿态记下来。

### 9.1 为什么三个角就够了

前面数过：$R$ 有 9 个元素、6 个约束（3 条长度为 1，3 对互相垂直），真正独立的只有 3 个。三个转角正好对上这 3 个自由度。

但光有三个数是没用的。同一组 $(30^\circ,45^\circ,60^\circ)$，先绕 $x$ 再绕 $y$ 再绕 $z$，和先绕 $z$ 再绕 $y$ 再绕 $x$，是两个姿态；绕固定轴和绕自身轴，又是两种结果；正方向还得按右手定则。所以完整的一句话至少要四样东西：轴顺序、固定轴还是自身轴、三个角的数值、正方向约定。

还有一件事：三个角并不保证在所有姿态下都唯一。9.6 要讲的万向节锁就是这种情形，同一个姿态可以写成无穷多组角度。

### 9.2 为什么有 12 种常用旋转顺序

轴要是能随便选，序列有无穷多条。可相邻两次绕同一根轴转，可以合成一次：先转 $a$ 再转 $b$，等于转 $a+b$。所以只看相邻轴不同的序列就够了。

三根轴、长度 3、相邻不重复，一共 12 种：

| 类型 | 轴顺序 |
| --- | --- |
| 三根轴各不相同 | XYZ、XZY、YXZ、YZX、ZXY、ZYX |
| 首尾同轴 | XYX、XZX、YXY、YZY、ZXZ、ZYZ |

严格叫法：第一组是 Tait–Bryan 角，第二组是 proper Euler angles。工程资料里常把两组都叫欧拉角，这篇也用这个宽泛的叫法。

这 12 种只是轴顺序。每一种还得再选固定轴还是自身轴，同一组角度乘出来的矩阵不一样。下面先看固定轴 XYZ。

### 9.3 固定轴 XYZ：为什么后转的矩阵放左边

设 $A$、$B$ 初始重合。$B$ 先绕 $A$ 的 $x$ 轴转 $\alpha$，再绕 $A$ 的 $y$ 轴转 $\beta$，最后绕 $A$ 的 $z$ 轴转 $\gamma$。三步绕的都是 $A$ 的轴，轴不跟着 $B$ 动，这叫固定轴（extrinsic）。

取一个跟着 $B$ 一起转的向量，它在 $B$ 里的坐标是 $v_0$。每转一步，就在 $A$ 里左乘一个基本旋转：

$$
\begin{aligned}
v_1 &= R_x(\alpha)v_0,\\
v_2 &= R_y(\beta)v_1,\\
v_3 &= R_z(\gamma)v_2.
\end{aligned}
$$

代进去：

$$
v_3 = R_z(\gamma)R_y(\beta)R_x(\alpha)v_0.
$$

括号里那串连乘就是 $\,{}^{A}R_B$：

$$
{}^{A}R_B = R_z(\gamma)R_y(\beta)R_x(\alpha).
$$

时间上先转 $x$，矩阵里 $R_x$ 却在最右边。这不是写反了。对列向量来说最右边的先作用，$v_0$ 先被 $R_x$ 乘，再被 $R_y$ 乘，最后才是 $R_z$。写代码时顺手打成 `Rx @ Ry @ Rz`，得到的其实是另一套约定。

把三个基本矩阵乘开，记 $c_\alpha=\cos\alpha$、$s_\alpha=\sin\alpha$，其余同理：

$$
{}^{A}R_B =
\begin{bmatrix}
c_\gamma c_\beta & c_\gamma s_\beta s_\alpha - s_\gamma c_\alpha & c_\gamma s_\beta c_\alpha + s_\gamma s_\alpha \\
s_\gamma c_\beta & s_\gamma s_\beta s_\alpha + c_\gamma c_\alpha & s_\gamma s_\beta c_\alpha - c_\gamma s_\alpha \\
-s_\beta & c_\beta s_\alpha & c_\beta c_\alpha
\end{bmatrix}.
$$

这个矩阵不用背，用的时候按上面的连乘现算就行。

### 9.4 算一遍：先绕固定 x 轴 45°，再绕固定 z 轴 90°

取 $\alpha=45^\circ$、$\beta=0^\circ$、$\gamma=90^\circ$，代入 9.3。先分别写出两个基本旋转：

$$
\begin{aligned}
R_z(90^\circ) &=
\begin{bmatrix}0&-1&0\\1&0&0\\0&0&1\end{bmatrix},\\
R_x(45^\circ) &=
\begin{bmatrix}1&0&0\\0&\frac{\sqrt2}{2}&-\frac{\sqrt2}{2}\\0&\frac{\sqrt2}{2}&\frac{\sqrt2}{2}\end{bmatrix}.
\end{aligned}
$$

按 9.3 的连乘顺序，${}^{A}R_B=R_z(90^\circ)R_x(45^\circ)$，乘出来：

$$
{}^{A}R_B =
\begin{bmatrix}0&-\frac{\sqrt2}{2}&\frac{\sqrt2}{2}\\1&0&0\\0&\frac{\sqrt2}{2}&\frac{\sqrt2}{2}\end{bmatrix}.
$$

取三位小数，$\sqrt2/2\approx0.7071$：

$$
{}^{A}R_B \approx
\begin{bmatrix}
0 & -0.7071 & 0.7071\\
1 & 0 & 0\\
0 & 0.7071 & 0.7071
\end{bmatrix}.
$$

按「一列一根轴」读：

- 第一列 $(0,1,0)^{\mathsf T}$：$B$ 的 $x$ 轴指向 $A$ 的正 $y$；
- 第二列 $(-\sqrt2/2,0,\sqrt2/2)^{\mathsf T}$：$B$ 的 $y$ 轴落在 $A$ 的 $xz$ 平面里，偏向 $-x$ 和 $+z$；
- 第三列 $(\sqrt2/2,0,\sqrt2/2)^{\mathsf T}$：$B$ 的 $z$ 轴也落在 $xz$ 平面里，偏向 $+x$ 和 $+z$。

第一列最好验。$B$ 的 $x$ 轴一开始和 $A$ 的 $x$ 轴重合，绕 $x$ 转 $45^\circ$ 时它不动，还是 $(1,0,0)^{\mathsf T}$；再绕 $z$ 转 $90^\circ$，$R_z(90^\circ)(1,0,0)^{\mathsf T}=(0,1,0)^{\mathsf T}$，正好是 $A$ 的正 $y$。

第二列也一样：$B$ 的 $y$ 轴先被 $R_x(45^\circ)$ 转到 $(0,\sqrt2/2,\sqrt2/2)^{\mathsf T}$，再被 $R_z(90^\circ)$ 转到 $(-\sqrt2/2,0,\sqrt2/2)^{\mathsf T}$。

### 9.5 自身轴旋转：为什么改成右乘

固定轴的轴在 $A$ 里不动。自身轴（intrinsic）的轴跟着 $B$ 转，转完第一步，$B$ 的 $y$ 轴已经不在 $A$ 的 $y$ 方向上了，第二步绕的是 $B$ 当前的 $y$ 轴。

设当前姿态是 ${}^{A}R_B$，要绕 $B$ 的某根当前轴转 $\theta$。这根轴在 $B$ 里的坐标是固定的，所以这一步在 $B$ 的坐标里就是一次基本旋转 $R_{\text{axis}}(\theta)$。换到 $A$ 里看，是

$$
{}^{A}R_{B'} = {}^{A}R_B\,R_{\text{axis}}(\theta),
$$

乘在右边。绕 $A$ 的固定轴转则反过来，乘在左边：

$$
{}^{A}R_{B'} = R_{\text{axis}}(\theta)\,{}^{A}R_B.
$$

自身轴 XYZ 从单位阵开始，时间上依次绕当前的 $x$、$y$、$z$：

$$
\begin{aligned}
R_1 &= R_x(\alpha),\\
R_2 &= R_x(\alpha)R_y(\beta),\\
R_3 &= R_x(\alpha)R_y(\beta)R_z(\gamma).
\end{aligned}
$$

和固定轴 XYZ 摆在一起：

| 约定 | 顺序与轴 | 矩阵乘积 |
| --- | --- | --- |
| 固定轴 XYZ | $x\to y\to z$，绕 $A$ 的轴 | $R_z(\gamma)R_y(\beta)R_x(\alpha)$ |
| 自身轴 XYZ | $x\to y\to z$，绕 $B$ 当前的轴 | $R_x(\alpha)R_y(\beta)R_z(\gamma)$ |

两者差的只是乘法顺序。也正因为这样，固定轴 XYZ 可以换成自身轴 ZYX 来算：固定轴 XYZ 用 $(\alpha,\beta,\gamma)$，自身轴 ZYX 用 $(\gamma,\beta,\alpha)$，展开都是

$$
R_z(\gamma)R_y(\beta)R_x(\alpha).
$$

按固定轴读，它是「先 $x$ 再 $y$ 再 $z$，角度 $\alpha,\beta,\gamma$」；按自身轴读，它是「先 $z$ 再 $y$ 再 $x$，角度 $\gamma,\beta,\alpha$」。换的时候轴顺序和角度要一起倒过来，只说「XYZ 等于 ZYX」是不对的。

这也是同一个姿态能有好几套角度写法的原因。对接别人的数据时，看到 RPY 三个数，先问清楚轴顺序和固定/自身，再动手算。

### 9.6 使用时还要注意什么

- **roll、pitch、yaw**：固定轴 XYZ 里，$\alpha$ 绕 $x$ 常叫 roll，$\beta$ 绕 $y$ 叫 pitch，$\gamma$ 绕 $z$ 叫 yaw。名字本身不带约定，看到 RPY 还是得问一句轴顺序和固定/自身。
- **万向节锁**：$\beta=\pm90^\circ$ 时，第一根轴和第三根轴转到同一条线上，三个角不再独立，同一个姿态有无穷多组 $(\alpha,\beta,\gamma)$。这是表示上的奇异，不是刚体转不动了。
- **求逆和插值**：从矩阵反解欧拉角、四元数、球面插值，都不在这篇展开。

## 后续

这个系列还剩两篇：轴角，讲用一根轴加一个角描述旋转；四元数，讲姿态表示和插值。它们和旋转矩阵、欧拉角都能互相换算，前提还是这篇的符号约定先固定下来。

## 参考

- [Modern Robotics 3.2.1：旋转矩阵（上）](https://modernrobotics.northwestern.edu/nu-gm-book-resource/3-2-1-rotation-matrices-part-1-of-2/)
- [Modern Robotics 3.2.1：旋转矩阵（下）](https://modernrobotics.northwestern.edu/nu-gm-book-resource/3-2-1-rotation-matrices-part-2-of-2/)
