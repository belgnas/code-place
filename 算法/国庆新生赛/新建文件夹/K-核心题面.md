# K. deepseek vs 豆包

## 题目描述

> 本题灵感来自：[【琵琶曲 | 大肥鱼 vs 豆包】](https://www.bilibili.com/video/BV1MNYy6WEgY/?share_source=copy_web&vd_source=f3ec6b84e0091c47f20866e62a1d8882)

**大肥鱼** 和 **豆姐** 正在玩一个射击游戏，后文统称为 **Deepseek** 和 **Doubao**，游戏规则如下：

有 $n$ 个弹夹，第 $i$ 个弹夹里有 $a_i$ 颗子弹。Deepseek 和 Doubao 轮流操作，Deepseek **先手**。

每次操作时：

1. 由当前 AI 娘 的对手选择一个有子弹（非空）的弹夹。
2. 当前 AI 娘 从指定弹夹中打出至少一颗子弹，可以打空该弹夹。

打出最后一颗子弹的 AI 娘 获胜。双方都采用最优策略，求获胜者。

## 输入格式

第一行输入测试用例数 $T$。

每个测试用例：

- 第一行输入整数 $n$。
- 第二行输入 $n$ 个整数 $a_1,a_2,\ldots,a_n$。

数据范围：$1 \le T \le 10^4$，$1 \le n \le 2 \cdot 10^5$，$1 \le a_i \le 10^9$，所有测试用例的 $n$ 之和不超过 $2 \cdot 10^5$。

## 输出格式

每个测试用例输出获胜者的名字：`Deepseek` 或 `Doubao`。

## 样例

### 输入

```text
3
3
1 2 3
1
1
5
10 3 4 7 4
```

### 输出

```text
Doubao
Deepseek
Deepseek
```

### 样例说明

第一组中，一种可能的游戏过程如下：

1. Doubao 选择第 $1$ 个弹夹，Deepseek 打出其中的 $1$ 颗子弹。
2. Deepseek 选择第 $3$ 个弹夹，Doubao 打出其中的 $2$ 颗子弹。
3. Doubao 选择第 $3$ 个弹夹，Deepseek 打出其中剩余的 $1$ 颗子弹。
4. Deepseek 选择第 $2$ 个弹夹，Doubao 打出其中的 $2$ 颗子弹，打出了最后一颗子弹并获胜。

第二组中，只有一个弹夹且其中只有一颗子弹。Doubao 只能选择这个弹夹，Deepseek 打出这颗子弹并获胜。
