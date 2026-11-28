---
{
  "title": "矩阵与矩阵运算",
  "summary": "从矩阵是什么、怎么加减乘、怎么转置，到逆矩阵的定义和几条运算规律。例子都是 2×2、3×3，能手算。",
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

矩阵乘法为什么是这个样子，点积视角只是其中一种解释。知乎上这个讨论说得比我清楚，值得看完再往下：[矩阵乘法的本质是什么？](https://www.zhihu.com/question/21351965)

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
