---
{
  "title": "矩阵与矩阵运算",
  "summary": "矩阵的定义和几种特殊矩阵，加减、标量乘、矩阵乘、转置，以及逆矩阵。矩阵乘法那节从五个角度看：方程组、投影、坐标映射、坐标变换、行列式。",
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

先给定义，再换五个角度看它到底在干什么。

$A$ 是 $m\times n$、$B$ 是 $n\times p$ 时，$AB$ 是 $m\times p$ 的矩阵，其中

$$c_{ij}=\sum_{k=1}^{n}a_{ik}b_{kj}$$

就是 $A$ 的第 $i$ 行和 $B$ 的第 $j$ 列做点积，对应元素相乘再相加。维度记一句：左边列数等于右边行数才能乘，结果取左边的行数、右边的列数。

$$\begin{pmatrix}1&2\\3&4\end{pmatrix}\begin{pmatrix}5&6\\7&8\end{pmatrix}=\begin{pmatrix}1\cdot5+2\cdot7&1\cdot6+2\cdot8\\3\cdot5+4\cdot7&3\cdot6+4\cdot8\end{pmatrix}=\begin{pmatrix}19&22\\43&50\end{pmatrix}$$

和数字乘法不一样的三件事：一般 $AB\neq BA$；$AB=O$ 推不出 $A=O$ 或 $B=O$；结合律和分配律还在，$(AB)C=A(BC)$、$A(B+C)=AB+AC$。

这五条性质光背没用，得知道乘法在几何上干了什么。下面五个角度，说的是同一件事的五层。

##### 1 方程组的几何解释

$Ax=b$ 就是把一组方程写在一起。二维里每条方程是一条直线，解是交点：

$$\begin{pmatrix}2&-1\\1&1\end{pmatrix}\begin{pmatrix}x\\y\end{pmatrix}=\begin{pmatrix}0\\2\end{pmatrix}$$

两行分别是 $2x-y=0$ 和 $x+y=2$，交在 $(2/3,\ 4/3)$，那就是解。

<figure>
  <img src="../assets/matrix/linear-system.png" alt="直线 2x-y=0 与 x+y=2 交于 (2/3, 4/3)" width="1240" height="1040">
  <figcaption>两条直线交于一点，交点的坐标就是解。</figcaption>
</figure>

同一件事按列读又是另一种说法：$b$ 是 $A$ 两列的线性组合，$x$ 是组合的系数。

$$\begin{pmatrix}0\\2\end{pmatrix}=\frac{2}{3}\begin{pmatrix}2\\1\end{pmatrix}+\frac{4}{3}\begin{pmatrix}-1\\1\end{pmatrix}$$

行视角看约束，列视角看组合，说的是一回事。再看一个更直白的组合例子：$A$ 的两列是 $(2,1)$ 和 $(-1,4)$，$x=(1,1)$，那么 $Ax=(1,5)$。

<figure class="narrow">
  <img src="../assets/matrix/column-combination.png" alt="两个列向量 (2,1) 和 (-1,4) 首尾相接合成 (1,5)" width="1120" height="1040">
  <figcaption>两列首尾相接，合起来就是 $Ax$。系数是 $x$ 的两个分量。</figcaption>
</figure>

解的情况只有三种：两线交于一点（唯一解）、平行（无解）、重合（无穷多解）。判据是两列是否线性无关，也就是行列式是不是 0，第 5 个角度会说这件事。

##### 2 投影角度的几何解释

$Ax$ 的第 $i$ 个分量，就是 $x$ 和 $A$ 第 $i$ 行的点积：

$$(Ax)_i=a_i\cdot x=|a_i|\,|x|\cos\theta$$

所以第 $i$ 行定义了一个方向，这个分量等于 $x$ 在那个方向上的投影长度，再乘上 $|a_i|$。

<figure>
  <img src="../assets/matrix/projection.png" alt="向量 x 在 x 轴方向和 45 度方向上的投影读数分别是 3.00 和 3.25" width="1200" height="1080">
  <figcaption>同一根 $x$，在两个方向上量出两个读数。换一行，就换一个方向。</figcaption>
</figure>

如果各行正好是标准正交基（比如 $(1,0)$、$(0,1)$），读数就是坐标；行不正交，读数是斜着量出来的，想换回坐标还得再解一层方程。所以矩阵乘法也可以读成：一次给你一组投影读数。

##### 3 坐标映射的几何解释

同一个向量，换一组基，坐标就变了。矩阵干的就是这个换算。

把 $R$ 个基向量按行排成 $A$，$M$ 个向量按列排成 $B$，$AB$ 的第 $m$ 列就是第 $m$ 个向量在这组基下的坐标。

举个例子，基取 $(1,1)$ 和 $(1,-1)$，向量 $(3,3)$：

$$(3,3)=3\cdot(1,1)+0\cdot(1,-1)$$

所以它在这组基下的坐标是 $(3,0)$。

<figure>
  <img src="../assets/matrix/basis-mapping.png" alt="单位方格乘 A 后变成平行四边形，(1,0) 到 (2,1)，(0,1) 到 (1,2)，(1,1) 到 (3,3)" width="1800" height="880">
  <figcaption>矩阵的列就是基向量被送到的地方，方格变成平行四边形。</figcaption>
</figure>

前提是基线性无关，否则信息丢了，换不回来。基正交归一时，坐标就是上一个角度里的那组投影读数；基不正交，就得解一次方程组才拿得到坐标。

##### 4 坐标变换的几何解释

线性变换不挪原点、不弯直线，只会在拉伸、旋转、错切、平移之间折腾。三种最基本的先看。

**4.1 缩放**

对角矩阵，横纵各乘一个系数：

$$\begin{pmatrix}a&0\\0&b\end{pmatrix}$$

<figure>
  <img src="../assets/matrix/scaling.png" alt="网格点在横轴放大两倍前后对比，单位方格被拉成长方形" width="1800" height="840">
  <figcaption>横轴放大两倍。单位方格变成 2×1 的长方形，面积也跟着翻倍。</figcaption>
</figure>

**4.2 旋转**

$$R(\theta)=\begin{pmatrix}\cos\theta&-\sin\theta\\\sin\theta&\cos\theta\end{pmatrix}$$

正交矩阵，转完长度和夹角都不变，行列式恒为 1。

<figure>
  <img src="../assets/matrix/rotation.png" alt="网格点整体逆时针旋转 35 度前后的对比" width="1800" height="840">
  <figcaption>转 35°。形状和面积都不变，只有方向变了。</figcaption>
</figure>

三维里三个轴各有一个，$R_y$ 的符号和另外两个相反，是右手定则决定的，写代码前对一遍：

$$R_x=\begin{pmatrix}1&0&0\\0&\cos\theta&-\sin\theta\\0&\sin\theta&\cos\theta\end{pmatrix},\quad R_y=\begin{pmatrix}\cos\theta&0&\sin\theta\\0&1&0\\-\sin\theta&0&\cos\theta\end{pmatrix},\quad R_z=\begin{pmatrix}\cos\theta&-\sin\theta&0\\\sin\theta&\cos\theta&0\\0&0&1\end{pmatrix}$$

**4.3 平移**

平移不是线性的，$T(x)=x+t$ 里那个 $t$ 破坏了 $T(0)=0$，2×2 矩阵做不出来。办法是给向量多加一位，写成 $(x,y,1)^T$：

$$\begin{pmatrix}1&0&t_x\\0&1&t_y\\0&0&1\end{pmatrix}\begin{pmatrix}x\\y\\1\end{pmatrix}=\begin{pmatrix}x+t_x\\y+t_y\\1\end{pmatrix}$$

<figure>
  <img src="../assets/matrix/translation.png" alt="三角形从原点附近平移到右上方，底下的网格保持不变" width="1800" height="840">
  <figcaption>平移只挪位置，不改形状，也不改刻度。</figcaption>
</figure>

这一位就是齐次坐标的来由。做投影时它不总是 1，算完拿前三行除以第四行才是真坐标。机器人里的坐标变换写成 $\begin{pmatrix}R&t\\0&1\end{pmatrix}$，把旋转和平移拼进一个 4×4，几次变换直接乘起来就行。

**4.4 一般矩阵的缩放与旋转分解**

任意一个矩阵，能不能看成"转一下、拉一下、再转回去"？

**4.4.1 对称矩阵**

能。对称矩阵一定可以写成

$$A=Q\Lambda Q^T$$

$Q$ 是正交矩阵（旋转），$\Lambda$ 是对角矩阵（缩放），$Q^T=Q^{-1}$ 就是转回去。拿前面那个 $A$ 试一下：

$$\begin{pmatrix}2&1\\1&2\end{pmatrix}=R(45^\circ)\begin{pmatrix}3&0\\0&1\end{pmatrix}R(-45^\circ)$$

意思是：顺着 $45^\circ$ 这条方向看，这个变换只是把横轴拉 3 倍、竖轴不动，拉完再转回原朝向。那两条不动的方向就是特征向量，$3$ 和 $1$ 是特征值。

<figure>
  <img src="../assets/matrix/eigen-axes.png" alt="单位方格沿 45 度方向拉伸 3 倍后成为平行四边形" width="1200" height="1120">
  <figcaption>沿 45° 拉 3 倍、垂直方向不动，方格就成了这个平行四边形。</figcaption>
</figure>

**4.4.2 一般矩阵**

一般方阵不能只用一个旋转，得用两个不同的：

$$A=U\Sigma V^T$$

先转一次（$V^T$），沿坐标轴拉（$\Sigma$），再转到另一个方向（$U$）。这就是奇异值分解。$\Sigma$ 对角线上那几个数叫奇异值，最大和最小的比值就是条件数，衡量"这个变换把误差放大多少倍"。

例子：

$$\begin{pmatrix}0&-1\\2&0\end{pmatrix}=R(90^\circ)\begin{pmatrix}2&0\\0&1\end{pmatrix}$$

先沿横轴拉 2 倍，再逆时针转 90°，就得到它。奇异值是 2 和 1，没有第二个旋转，这种算特例。

##### 5 行列式变换的代数解释

2×2 矩阵的行列式是 $ad-bc$，它的几何意义是：两条列向量围成的平行四边形面积，带正负号。

$$\det\begin{pmatrix}2&1\\1&2\end{pmatrix}=2\cdot2-1\cdot1=3$$

正好对应 4.4.1 里的「拉 3 倍」，特征值乘起来就是行列式，$3\times1=3$。

几条用得上的性质：

- $\det(AB)=\det A\cdot\det B$，两次变换的面积因子相乘；
- $\det(A^{-1})=1/\det A$，倒着做就除回去；
- $\det=0$ 意味着平面被压成一条线（降维），信息丢了，矩阵不可逆，对应第 1 个角度里的无解或无穷多解；
- 负号表示定向翻转（镜像），不是面积变成负的。三维里是体积，$n$ 阶就是 $n$ 维体积。

所以行列式并不只是一个算出来的数，它量化了"这个变换把空间放大（或压扁）了多少"。

写代码时注意，numpy 里 `A @ B` 才是矩阵乘法，`A * B` 是逐元素相乘，两个都不报错，结果完全不同。知乎上这个讨论把这几层讲得更细，可以对着看：[矩阵乘法的本质是什么？](https://www.zhihu.com/question/21351965)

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
