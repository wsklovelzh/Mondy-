---
{
  "title": "矩阵与矩阵运算",
  "summary": "矩阵的定义和几种特殊矩阵，加减、标量乘、矩阵乘、转置，以及逆矩阵。矩阵乘法那节讲三层：行乘列、按列组合、基向量被送到哪。",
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

#### 2.2.2 矩阵运算

先给定义，再说它在几何上干了什么。

$A$ 是 $m\times n$、$B$ 是 $n\times p$ 时，$AB$ 是 $m\times p$ 的矩阵，其中

$$c_{ij}=\sum_{k=1}^{n}a_{ik}b_{kj}$$

就是 $A$ 的第 $i$ 行和 $B$ 的第 $j$ 列做点积，对应元素相乘再相加。维度记一句：左边列数等于右边行数才能乘，结果取左边的行数、右边的列数。

$$\begin{pmatrix}1&2\\3&4\end{pmatrix}\begin{pmatrix}5&6\\7&8\end{pmatrix}=\begin{pmatrix}1\cdot5+2\cdot7&1\cdot6+2\cdot8\\3\cdot5+4\cdot7&3\cdot6+4\cdot8\end{pmatrix}=\begin{pmatrix}19&22\\43&50\end{pmatrix}$$

和数字乘法不一样的三件事：

- 一般 $AB\neq BA$，有时候 $AB$ 能乘、$BA$ 的形状根本不匹配；
- $AB=O$ 推不出 $A=O$ 或 $B=O$，随便找两个非零矩阵乘一下就能反证；
- 结合律、分配律还在：$(AB)C=A(BC)$，$A(B+C)=AB+AC$。

行乘列只是算法。换成列来看：$AB$ 的第 $j$ 列，等于 $A$ 乘 $B$ 的第 $j$ 列，所以拿 $x$ 去乘 $A$，结果就是把 $A$ 的各列按 $x$ 的分量加起来。

举个例子，$A=\begin{pmatrix}2&-1\\1&4\end{pmatrix}$，$x=(1,1)$：

$$Ax=1\cdot\begin{pmatrix}2\\1\end{pmatrix}+1\cdot\begin{pmatrix}-1\\4\end{pmatrix}=\begin{pmatrix}1\\5\end{pmatrix}$$

<figure class="narrow">
  <img src="../assets/matrix/column-combination.png" alt="两个列向量 (2,1) 和 (-1,4) 首尾相接合成 (1,5)" width="1120" height="1040">
  <figcaption>两列首尾相接，合起来就是 $Ax$。系数是 $x$ 的两个分量。</figcaption>
</figure>

再往下问一句：为什么矩阵的列长这样，而不是别的数？因为一列就是基向量被送到的地方。

$A=\begin{pmatrix}2&1\\1&2\end{pmatrix}$ 作用在 $(1,0)$ 上得到第一列 $(2,1)$，作用在 $(0,1)$ 上得到第二列 $(1,2)$，那么 $(1,1)=(1,0)+(0,1)$ 自然被送到 $(2,1)+(1,2)=(3,3)$。单位方格跟着变成一个平行四边形。

<figure>
  <img src="../assets/matrix/basis-mapping.png" alt="单位方格乘 A 后变成平行四边形，(1,0) 到 (2,1)，(0,1) 到 (1,2)，(1,1) 到 (3,3)" width="1800" height="880">
  <figcaption>基向量被送到两个列向量上，方格只剩形状变了：正方形变成平行四边形。</figcaption>
</figure>

所以矩阵乘法就是把线性变换写成算式：原点不动，直线还是直线，平行还是平行。两个变换接起来就是矩阵相乘，先 $B$ 后 $A$ 记作 $AB$，因为 $(AB)x=A(Bx)$。顺序不能换、$(AB)^{-1}=B^{-1}A^{-1}$ 要倒着撤，都从这条来。

这个 $A$ 还能拆开看：

$$\begin{pmatrix}2&1\\1&2\end{pmatrix}=R(45^\circ)\begin{pmatrix}3&0\\0&1\end{pmatrix}R(-45^\circ)$$

意思是：顺着 $45^\circ$ 那条方向看过去，这个变换只是「横着拉 3 倍、竖着不动」，拉完再转回原来的朝向。那两条不动方向就是特征向量，$3$ 和 $1$ 是特征值。对称矩阵都能这么拆成「转、拉、转回来」；一般方阵差一点，得用两个不同的旋转夹一个缩放（SVD）。

缩放、旋转、平移这三种最常用的，写成矩阵是这样。

缩放就是对角矩阵，横纵各乘一个系数：

<figure>
  <img src="../assets/matrix/scaling.png" alt="网格点在横轴放大两倍前后对比，单位方格被拉成长方形" width="1800" height="840">
  <figcaption>横轴放大两倍。单位方格变成 2×1 的长方形，面积也跟着翻倍。</figcaption>
</figure>

旋转就是一个正交矩阵，转完长度和夹角都不变：

$$R(\theta)=\begin{pmatrix}\cos\theta&-\sin\theta\\\sin\theta&\cos\theta\end{pmatrix}$$

<figure>
  <img src="../assets/matrix/rotation.png" alt="网格点整体逆时针旋转 35 度前后的对比" width="1800" height="840">
  <figcaption>转 35°。形状和面积都不变，只有方向变了。</figcaption>
</figure>

三维里三个轴各有一个。$R_y$ 的符号和另外两个相反，是右手定则决定的，写代码前对一遍：

$$R_x=\begin{pmatrix}1&0&0\\0&\cos\theta&-\sin\theta\\0&\sin\theta&\cos\theta\end{pmatrix},\quad R_y=\begin{pmatrix}\cos\theta&0&\sin\theta\\0&1&0\\-\sin\theta&0&\cos\theta\end{pmatrix},\quad R_z=\begin{pmatrix}\cos\theta&-\sin\theta&0\\\sin\theta&\cos\theta&0\\0&0&1\end{pmatrix}$$

平移不是线性的，$T(x)=x+t$ 里那个 $t$ 破坏了 $T(0)=0$，2×2 矩阵做不出来。办法是给向量多加一位，写成 $(x,y,1)^T$：

$$\begin{pmatrix}1&0&t_x\\0&1&t_y\\0&0&1\end{pmatrix}\begin{pmatrix}x\\y\\1\end{pmatrix}=\begin{pmatrix}x+t_x\\y+t_y\\1\end{pmatrix}$$

<figure>
  <img src="../assets/matrix/translation.png" alt="三角形从原点附近平移到右上方，底下的网格保持不变" width="1800" height="840">
  <figcaption>平移只挪位置，不改形状，也不改刻度。</figcaption>
</figure>

这一位就是齐次坐标的来由。做投影时它不总是 1，算完拿前三行除以第四行才是真坐标。机器人里的坐标变换写成 $\begin{pmatrix}R&t\\0&1\end{pmatrix}$，把旋转和平移拼进一个 4×4，几次变换直接乘起来就行。

知乎上这个讨论讲的就是这一层，可以对着看：[矩阵乘法的本质是什么？](https://www.zhihu.com/question/21351965)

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
