# code-place

> 一个持续维护的个人编程学习、算法竞赛与后端工程仓库，用于沉淀源码、题解、算法模板、技术长文和阶段复盘。

仓库目前以 **算法竞赛 / LeetCode（C++）** 和 **Java / Spring Boot 后端学习** 为双主线，同时归档了 C、Python、操作系统、计算机网络、MySQL、Linux、Git、Markdown 等计算机基础与工具笔记。

这里不是一个统一构建的单体工程——不同目录对应不同课程、比赛或实战子项目，适合按主题独立浏览与编译。

---

## 快速导航

| 方向 | 入口 | 主要内容 |
| --- | --- | --- |
| 算法竞赛 & LeetCode | [算法](算法/) · [LeetCode 专题](算法/LeetCode/) | Codeforces、AtCoder、牛客、蓝桥杯、省赛/校赛源码与题解；按灵神题单组织的 LeetCode 专题刷题与出题归档 |
| Java & Spring Boot 后端 | [AI_backend_development](AI_backend_development/) · [java](java/) | 面向 C/C++ 背景编写的 Java 核心/反射/Maven/Spring Boot 体系长文、手写 MiniIoC 及 `book-api` 项目 |
| C++ 系统学习 | [c++](c++/) | 从基础语法、面向对象、STL、模板泛型、Modern C++ 到多文件项目的完整学习路线与算法模板 |
| 计算机基础 | [操作系统](操作系统/) · [计算机网络](计算机网络/) · [mysql](mysql/) · [linux](linux/) | 操作系统课程笔记、内网穿透与异地组网实战、MySQL 学习笔记、Linux 命令与权限实操手册 |
| 其他语言与工具 | [c](c/) · [python](python/) · [git](git/) · [markdown](markdown/) · [claude](claude/) | C 入门、Python/XPath 语法详解、Git 完整使用教程、Markdown 示范与 AI 工具配置参考 |
| 学习管理 | [0.计划](0.计划/) · [0.模板](0.模板/) · [0.日记](0.日记/) | 阶段路线规划、刷题语言与职业方向分析、题解/复盘模板及日常记录 |

---

## 算法竞赛与刷题

[算法目录](算法/) 分为**系统专题刷题**与**赛事归档**两部分：

- **[LeetCode 专题精刷](算法/LeetCode/)**：配套 [刷题策略与题单索引](算法/LeetCode/docs/00-题单与策略.md) 与 [进度看板](算法/LeetCode/进度看板.md)，目前已覆盖滑动窗口与双指针、二分算法、链表、二叉树、回溯、递归、动态规划 7 个专题（每题均配对 `.cpp` 源码与 `.md` 复盘题解）。
- **赛事归档**：
  - Codeforces（Div. 1+2 / Div. 2 / Div. 3 / Div. 4 / Educational Round）
  - AtCoder Beginner Contest
  - 牛客周赛、练习赛与挑战赛
  - 蓝桥杯多校模拟赛、CCPC / 省赛 / 校内训练赛
  - [国庆新生赛](算法/国庆新生赛/)（校赛命题工作区：题面、标程、出题验题脚本与评测数据）
  - [散题与专题练习](算法/散题/)
- **[C++ 算法模板库](c++/算法模板/)**：集中整理了排序、二分、高精度、前缀和与差分、双指针、位运算、离散化、区间合并、链表/栈/队列/单调栈/单调队列、KMP、Trie、并查集、堆、哈希表、DFS/BFS、树与图遍历、最短路、最小生成树、二分图等常用模板。

---

## Java 与后端工程

Java 与后端开发分为基础练习与工程化进阶两条路径：

- **[Java 与 Spring Boot 体系进阶](AI_backend_development/)**：从底层机制出发整理的可复刻长文教程与配套实战代码：
  - 语言与核心机制：[Java 语言基础详解](AI_backend_development/Java语言基础详解.md) · [Java 面向对象详解](AI_backend_development/Java面向对象详解.md) · [Java 常用核心类详解](AI_backend_development/Java常用核心类详解.md) · [Java 反射与注解详解](AI_backend_development/Java反射与注解详解.md)（配套手写 [MiniIoC 反射练习](AI_backend_development/反射练习/)） · [Javadoc 详解](AI_backend_development/Javadoc详解.md)
  - 工程化与框架：[Maven 详解](AI_backend_development/Maven详解.md) · [Spring Boot 详解](AI_backend_development/SpringBoot详解.md) · [book-api](AI_backend_development/book-api/)（基于 Spring Boot + Maven 的图书管理 API 演进项目）
- **[早期 Java 课程代码](java/)**：
  - [黑马程序员](java/黑马程序员/)：按变量、运算符、流程控制、数组、方法与面向对象分目录练习。
  - [java喵](java/java喵/)：按 `day01` ~ `day19` 推进，延伸至异常、文件 I/O、多线程同步与 TCP/UDP 网络编程。

---

## C++ 系统学习

[c++ 目录](c++/) 按照从语法底层到现代特性的顺序组织：

1. [01-基础语法](c++/01-基础语法/)：变量、数据类型、运算符、流程控制和数组
2. [02-指针函数结构体](c++/02-指针函数结构体/)：函数基础与重载、指针和结构体
3. [03-内存与引用](c++/03-内存与引用/)：C++ 内存分区模型、动态内存和引用
4. [04-面向对象](c++/04-面向对象/)：封装、构造与析构、继承、多态和运算符重载
5. [05-STL标准库](c++/05-STL标准库/)：常用容器（`string`/`vector`/`deque`/`list`/`set`/`map`）、迭代器与算法
6. [06-模板与泛型](c++/06-模板与泛型/)：函数模板、类模板、模板特化与可变参数模板
7. [07-异常与文件IO](c++/07-异常与文件IO/)：异常处理、RAII 与文件/字符串流读写
8. [08-构建工具](c++/08-构建工具/)：CMake 等 C++ 多文件构建基础
9. [ModernCpp](c++/ModernCpp/)：类型推导、Lambda 表达式、智能指针、移动语义与多线程生产者-消费者模型

### 代表项目与复盘

- [C++17 学生信息管理系统](c++/项目/02-学生信息管理系统/)：多文件 C++17 项目（支持 CMake 或 `g++ -std=c++17` 直接编译），综合运用泛型仓库 `Repository<T>`、多态继承、`unique_ptr`、Lambda 与 CSV 文件持久化。
- [C++ 算法竞赛编程习惯整理](c++/编程习惯整理.md) & [C++ 编程习惯深度分析](c++/C++编程习惯深度分析.md)：基于仓库历史竞赛代码的模板、命名与常见模式统计复盘。

---

## 计算机基础与常用工具

- [操作系统](操作系统/)：操作系统核心概念与章节笔记
- [计算机网络](计算机网络/)：[内网穿透与异地组网实战](计算机网络/内网穿透与异地组网实战.md)（NAT 打洞、中继原理与排障全记录）
- [mysql](mysql/)：[MySQL 学习笔记](mysql/MySQL_study.md)
- [linux](linux/)：[Linux 常用指令](linux/linux指令.md) · [Linux 用户与共享目录操作手册](linux/课时作业-Linux用户与共享目录操作手册.md)
- [python](python/)：[XPath 语法详解](python/XPath语法详解.md)
- [git](git/)：[Git 使用教程](git/02-Git使用教程.md)
- [markdown](markdown/)：[Markdown 语法示范文章](markdown/01-Markdown语法示范文章.md) · [Markdown 语法使用教程](markdown/02-Markdown语法使用教程.md)

---

## 仓库说明

- 本仓库用于个人学习、竞赛训练、项目演进与技术资料归档，各子目录按自身工具链（`g++` / CMake / Maven / JDK）独立编译运行。
- 本地缓存、编译产物及个人非公开资料已通过 [.gitignore](.gitignore) 隔离。
- 仓库中引用的竞赛题面及第三方课程资料，其相关权利归原作者或对应平台所有。
