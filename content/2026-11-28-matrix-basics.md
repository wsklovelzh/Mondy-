---
{
  "title": "矩阵与矩阵运算",
  "summary": "从矩阵是什么、怎么加减乘、怎么转置，到逆矩阵的定义和几条运算规律，最后用线性变换解释乘法为什么这么算。例子都是 2×2、3×3，能手算。",
  "kind": "笔记",
  "tags": ["线性代数", "矩阵"],
  "example": false
}
---

后面要用的东西，大半落在这几个运算上：解方程组、坐标变换、雅可比，都是矩阵在乘来乘去。这篇先把定义和运算过一遍，例子用小矩阵，能手算的那种。

## 1 矩阵介绍

### 1.1 矩阵定义

$m\times n$ 个数按 $m$ 行 $n$ 列排成一个矩形，就叫矩阵：

$$A=\begin{pmatrix}a_{11}&a_{12}&\cdots&a_{1n}\\a_{21}&a_{22}&\cdots&a_{2n}\\\vdots&\vdots&&\vdots\\a_{m1}&a_{m2}&\cdots&a_{mn}\end{pmatrix}$$

$a_{ij}$ 是第 $i$ 行第 $j$ 列的元素，$m=n$ 时叫 $n$ 阶方阵。只有一行的叫行向量，只有一列的叫列向量，不特别说明时说的向量都是列向量。

$m\times n$ 叫矩阵的型。型不一样就是不同的矩阵，元素相同也不行。

### 1.2 零矩阵

所有元素都是 0，记 $O$，要强调型就写 $O_{m\times n}$。地位和数字里的 0 差不多：

$$A+O=A,\qquad A-O=A$$

注意 $O_{2\times3}\neq O_{3\times2}$，型不同连加都加不了。

### 1.3 单位矩阵

主对角线全是 1、其余全 0 的方阵，记 $I_n$：

$$I_3=\begin{pmatrix}1&0&0\\0&1&0\\0&0&1\end{pmatrix}$$

它相当于数字里的 1：$AI=IA=A$。只有方阵才有单位矩阵，所以一般不写型。

## 2 矩阵的运算

### 2.1 加减法

同型矩阵对应位置相加减，$c_{ij}=a_{ij}\pm b_{ij}$：

$$\begin{pmatrix}1&2\\3&4\end{pmatrix}+\begin{pmatrix}5&6\\7&8\end{pmatrix}=\begin{pmatrix}6&8\\10&12\end{pmatrix}$$

型不同就不能加减。满足 $A+B=B+A$、$(A+B)+C=A+(B+C)$。

### 2.2 乘法运算

#### 2.2.1 标量乘法

一个数乘矩阵，每个元素都乘：$kA=(ka_{ij})$。满足

$$k(A+B)=kA+kB,\quad(k+l)A=kA+lA,\quad k(lA)=(kl)A$$

#### 2.2.2 矩阵乘法

这一步最容易错：不是对应位置相乘。

$A$ 是 $m\times n$、$B$ 是 $n\times p$ 时，$AB$ 是 $m\times p$ 的矩阵，其中

$$c_{ij}=\sum_{k=1}^{n}a_{ik}b_{kj}$$

说白就是：$A$ 的第 $i$ 行和 $B$ 的第 $j$ 列做点积，对应元素相乘再相加。

维度记住一句：左边列数等于右边行数才能乘，结果取左边的行数、右边的列数。

$$\begin{pmatrix}1&2\\3&4\end{pmatrix}\begin{pmatrix}5&6\\7&8\end{pmatrix}=\begin{pmatrix}1\cdot5+2\cdot7&1\cdot6+2\cdot8\\3\cdot5+4\cdot7&3\cdot6+4\cdot8\end{pmatrix}=\begin{pmatrix}19&22\\43&50\end{pmatrix}$$

和数字乘法不一样的三件事：

- 一般 $AB\neq BA$，有时候 $AB$ 能乘、$BA$ 的形状根本不匹配；
- $AB=O$ 推不出 $A=O$ 或 $B=O$，随便找两个非零矩阵乘一下就能反证；
- 结合律、分配律还在：$(AB)C=A(BC)$，$A(B+C)=AB+AC$。

还有两种看法，后面解方程组会一直用：

- $AB$ 的第 $j$ 列，等于 $A$ 乘 $B$ 的第 $j$ 列；
- $AB$ 的第 $i$ 行，等于 $A$ 的第 $i$ 行乘 $B$。

矩阵乘法为什么是这个样子，先记住行乘列能算就行。第 4 节换个角度，从线性变换把这件事再说一遍；知乎上这篇讨论讲的就是这一层，可以对着看：[矩阵乘法的本质是什么？](https://www.zhihu.com/question/21351965)

写代码时注意，numpy 里 `A @ B` 才是矩阵乘法，`A * B` 是逐元素相乘。两个都不报错，但结果完全是两回事。

### 2.3 转置运算

行列对调，记 $A^T$，即 $(A^T)_{ij}=a_{ji}$。$m\times n$ 的转置变成 $n\times m$。

$$\begin{pmatrix}1&2&3\\4&5&6\end{pmatrix}^T=\begin{pmatrix}1&4\\2&5\\3&6\end{pmatrix}$$

性质：

- $(A^T)^T=A$
- $(A+B)^T=A^T+B^T$
- $(kA)^T=kA^T$
- $(AB)^T=B^TA^T$，顺序要反过来

$A^T=A$ 的方阵叫对称矩阵，协方差矩阵、惯性张量都是这种。

## 3 重要定义

### 3.1 矩阵的逆

#### 3.1.1 定义

对方阵 $A$，如果存在同阶方阵 $B$ 使

$$AB=BA=I$$

就称 $A$ 可逆，$B$ 叫 $A$ 的逆，记 $A^{-1}$。逆存在就是唯一的。

只有方阵才谈逆，而且不是每个方阵都有。零矩阵就没有。2×2 有现成公式：

$$A=\begin{pmatrix}a&b\\c&d\end{pmatrix}\quad\Longrightarrow\quad A^{-1}=\frac{1}{ad-bc}\begin{pmatrix}d&-b\\-c&a\end{pmatrix}$$

分母 $ad-bc$ 是行列式。它等于 0 的时候公式没法用，矩阵不可逆，这种矩阵叫奇异矩阵。

#### 3.1.2 运算规律

- $(A^{-1})^{-1}=A$
- $(kA)^{-1}=\dfrac{1}{k}A^{-1}$，$k\neq0$
- $(AB)^{-1}=B^{-1}A^{-1}$，顺序反过来，和转置那条一样
- $(A^T)^{-1}=(A^{-1})^T$

最后这条和转置的关系，推坐标变换的时候经常用得上。

实际算的时候别手写求逆。解 $Ax=b$ 用 `np.linalg.solve(A, b)`，比先算 $A^{-1}$ 再乘要稳，也快。

## 4 矩阵作为线性变换

前面一直在讲怎么算，这一节说为什么长这样。

线性变换就是把向量变成向量，并且保持加法和数乘：

$$T(\alpha x+\beta y)=\alpha T(x)+\beta T(y)$$

这个条件很强，强到只要知道基向量被送到哪，整个变换就定了。二维里任取 $x=x_1e_1+x_2e_2$：

$$T(x)=x_1T(e_1)+x_2T(e_2)$$

把 $T(e_1)$、$T(e_2)$ 当作两列排成一个矩阵 $A$，上面这个式子就是 $T(x)=Ax$。

所以矩阵的第 $j$ 列不是随便排的，它就是 $e_j$ 被送到的地方。

举个例子，$A=\begin{pmatrix}2&1\\0&1\end{pmatrix}$：

$$Ae_1=\begin{pmatrix}2\\0\end{pmatrix},\qquad Ae_2=\begin{pmatrix}1\\1\end{pmatrix}$$

$e_1$ 被横着拉长了一倍，$e_2$ 往右上斜过去。单位方格被压成一个平行四边形，面积从 1 变成 2，这个 2 就是 $\det A$，下一篇再算。

复合两个变换就是矩阵乘法。先做 $B$ 再做 $A$，整体作用在 $x$ 上是 $A(Bx)=(AB)x$，所以“接起来”对应“乘起来”。这条一成立，前面那些性质就都有了来由：

- 顺序有意义，一般 $AB\neq BA$：先转再拉，和先拉再转，结果不一样；
- 结合律天然成立：三个变换接起来，先接前两个还是后两个，不影响最终映射；
- $(AB)^{-1}=B^{-1}A^{-1}$：撤销要倒着来，先撤 $A$ 再撤 $B$。

行乘列那套点积，只是“把结果算出来”的办法：要 $Ax$ 的第 $i$ 个分量，就拿 $A$ 的第 $i$ 行去点乘 $x$。计算规则和几何意义是两件事，知乎上那篇讨论一直讲的就是后者。

旋转是最常见的例子：

$$R(\theta)=\begin{pmatrix}\cos\theta&-\sin\theta\\\sin\theta&\cos\theta\end{pmatrix}$$

它的第一列 $(\cos\theta,\ \sin\theta)^T$ 就是 $e_1$ 转过去的方向，取 $\theta=90^\circ$ 得

$$R(90^\circ)=\begin{pmatrix}0&-1\\1&0\end{pmatrix},\qquad R(90^\circ)\begin{pmatrix}x\\y\end{pmatrix}=\begin{pmatrix}-y\\x\end{pmatrix}$$

麦轮那篇里 $\omega\times r_i$ 展开出来的 $(-\omega y_i,\ \omega x_i)$ 就是这个矩阵乘上 $r_i$ 再乘 $\omega$。叉积那套写法背后，其实是一个 90° 旋转。

代码里验证一下很快：

```python
import numpy as np

R = np.array([[0, -1], [1, 0]])
print(R @ np.array([1, 0]))   # [0 1]，e1 转到了 y 轴
print(R @ np.array([0, 1]))   # [-1 0]
```

## 5 坐标、基和几种常见变换

### 5.1 坐标其实是在基上量出来的

平时默认拿 $(1,0)$、$(0,1)$ 当基，所以坐标和向量看起来是一回事，很省事。但基可以换：二维里随便两个线性无关的向量（不在同一条直线上）都能当基，各自除以自己的长度，还能变成单位长度。

换基之后，同一个向量的坐标就变了，向量本身没动。

举个具体的。$A=\begin{pmatrix}2&-1\\1&4\end{pmatrix}$ 的两列分别是 $(2,1)$ 和 $(-1,4)$，$x=(1,1)$，那么

$$Ax=1\cdot\begin{pmatrix}2\\1\end{pmatrix}+1\cdot\begin{pmatrix}-1\\4\end{pmatrix}=\begin{pmatrix}1\\5\end{pmatrix}$$

乘法在这里就是"按列组合"，$x$ 的两个分量就是组合的系数。

<figure class="narrow">
  <img src="../assets/matrix/column-combination.png" alt="两个列向量 (2,1) 和 (-1,4) 首尾相接合成 (1,5)" width="1120" height="1040">
  <figcaption>两列首尾相接，合起来就是 $Ax$。系数是 $x$ 的两个分量。</figcaption>
</figure>

一般情形也是这样：有 $M$ 个 $N$ 维向量，想用另一组 $R$ 个 $N$ 维基向量来表示它们，把 $R$ 个基按行排成 $A$，$M$ 个向量按列排成 $B$，那么 $AB$ 的第 $m$ 列，就是第 $m$ 个向量在这组新基下的坐标。

### 5.2 缩放

对角矩阵最简单：$\begin{pmatrix}s_x&0\\0&s_y\end{pmatrix}$ 把横坐标乘 $s_x$、纵坐标乘 $s_y$。

<figure>
  <img src="../assets/matrix/scaling.png" alt="网格点在横轴放大两倍前后对比，单位方格被拉成长方形" width="1800" height="840">
  <figcaption>横轴放大两倍。单位方格变成 2×1 的长方形，面积也跟着翻倍。</figcaption>
</figure>

### 5.3 旋转

前面写过的 $R(\theta)$，网格整体转过去，格子之间的夹角和面积都不变。

<figure>
  <img src="../assets/matrix/rotation.png" alt="网格点整体逆时针旋转 35 度前后的对比" width="1800" height="840">
  <figcaption>转 35°。形状不变，只有方向变了。</figcaption>
</figure>

三维里三个轴各有一个：

$$R_x(\theta)=\begin{pmatrix}1&0&0\\0&\cos\theta&-\sin\theta\\0&\sin\theta&\cos\theta\end{pmatrix},\quad R_y(\theta)=\begin{pmatrix}\cos\theta&0&\sin\theta\\0&1&0\\-\sin\theta&0&\cos\theta\end{pmatrix},\quad R_z(\theta)=\begin{pmatrix}\cos\theta&-\sin\theta&0\\\sin\theta&\cos\theta&0\\0&0&1\end{pmatrix}$$

$R_y$ 的符号和另外两个不一样，因为绕 $y$ 轴转是从 $z$ 转向 $x$，右手定则决定的。写代码前对一下符号，这里错一次要找很久。

### 5.4 平移：得靠齐次坐标

平移不是线性的。$T(x)=x+t$ 里那个 $t$ 破坏了 $T(0)=0$，所以二维的 2×2 矩阵做不出平移。

办法是给向量多加一位。二维点 $(x,y)$ 写成 $(x,y,1)^T$，平移就变成了矩阵乘法：

$$\begin{pmatrix}1&0&t_x\\0&1&t_y\\0&0&1\end{pmatrix}\begin{pmatrix}x\\y\\1\end{pmatrix}=\begin{pmatrix}x+t_x\\y+t_y\\1\end{pmatrix}$$

<figure>
  <img src="../assets/matrix/translation.png" alt="三角形从原点附近平移到右上方，底下的网格保持不变" width="1800" height="840">
  <figcaption>平移只挪位置，不改形状，也不改网格刻度。</figcaption>
</figure>

三维同理，写成 $(x,y,z,1)^T$，用 4×4 矩阵：

$$\begin{pmatrix}X'\\Y'\\Z'\\1\end{pmatrix}=\begin{pmatrix}1&0&0&t_x\\0&1&0&t_y\\0&0&1&t_z\\0&0&0&1\end{pmatrix}\begin{pmatrix}X\\Y\\Z\\1\end{pmatrix}$$

这一位多出来的 1 就是齐次坐标的来由。做投影时它不总是 1，算完之后再拿前三行除以第四行，才是真正的坐标：

$$\begin{pmatrix}X\\Y\\Z\\W\end{pmatrix}\;\Longrightarrow\;\begin{pmatrix}X/W\\Y/W\\Z/W\end{pmatrix}$$

机器人里的坐标变换写成 $\begin{pmatrix}R&t\\0&1\end{pmatrix}$，就是把旋转和平移拼进一个 4×4 矩阵，这样连续几次变换可以直接乘起来，不用分开算。
